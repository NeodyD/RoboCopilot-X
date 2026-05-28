"""Workspace indexer — parse and index ROS2 workspace files for RAG.

Walks the workspace directory, extracts metadata (package name, node names,
topics, services, message types, dependencies), and builds a searchable
index stored as JSON. Supports Python and XML (package.xml, launch files,
URDF/Xacro) file types.

Index format::

    {
        "version": 1,
        "root": "/workspace",
        "indexed_at": "2026-05-22T12:00:00Z",
        "packages": { "<pkg>": { ... } },
        "files": [ { "path": ..., "language": ..., "symbols": [...] } ]
    }
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..logging import get_logger

log = get_logger("rag.indexer")

# ---------------------------------------------------------------------------
# Data structures
# ---------------------------------------------------------------------------


@dataclass(slots=True)
class FileEntry:
    """A single indexed file."""

    path: str
    language: str
    size_bytes: int = 0
    symbols: list[str] = field(default_factory=list)
    topics: list[dict[str, str]] = field(default_factory=list)
    services: list[str] = field(default_factory=list)
    message_types: list[str] = field(default_factory=list)
    dependencies: list[str] = field(default_factory=list)
    snippet: str = ""  # first N lines of content for context


@dataclass(slots=True)
class PackageEntry:
    """A ROS2 package extracted from the workspace."""

    name: str
    path: str
    package_xml: str | None = None
    build_type: str = "ament_python"
    dependencies: list[str] = field(default_factory=list)
    executables: list[str] = field(default_factory=list)
    nodes: list[str] = field(default_factory=list)


@dataclass(slots=True)
class Index:
    """Top-level index object."""

    version: int = 1
    root: str = ""
    indexed_at: str = ""
    packages: dict[str, dict[str, Any]] = field(default_factory=dict)
    files: list[dict[str, Any]] = field(default_factory=list)


# ---------------------------------------------------------------------------
# Indexer
# ---------------------------------------------------------------------------

# File extensions we index
_INDEXABLE_EXTENSIONS = {
    ".py",
    ".xml",
    ".yaml",
    ".yml",
    ".xacro",
    ".urdf",
    ".launch",
    ".md",
    ".txt",
    ".cfg",
}

# Max snippet lines per file
_MAX_SNIPPET_LINES = 20


class WorkspaceIndexer:
    """Index a ROS2 workspace directory for retrieval."""

    def __init__(self, workspace_dir: Path, max_file_bytes: int = 512_000) -> None:
        self._root = workspace_dir.resolve()
        self._max_file_bytes = max_file_bytes

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    def build_index(self) -> Index:
        """Walk the workspace and build a complete index."""
        if not self._root.exists():
            log.warning(f"Workspace directory does not exist: {self._root}")
            return Index(root=str(self._root), indexed_at=self._now())

        packages = self._discover_packages()
        files = self._index_files()

        idx = Index(
            root=str(self._root),
            indexed_at=self._now(),
            packages={name: self._package_to_dict(pkg) for name, pkg in packages.items()},
            files=[self._file_to_dict(f) for f in files],
        )
        log.info(
            f"Indexed workspace: {len(idx.packages)} packages, {len(idx.files)} files",
        )
        return idx

    def build_index_json(self) -> str:
        """Build the index and return as JSON string."""
        idx = self.build_index()
        return json.dumps(self._index_to_dict(idx), indent=2, ensure_ascii=False)

    # ------------------------------------------------------------------
    # Package discovery
    # ------------------------------------------------------------------

    def _discover_packages(self) -> dict[str, PackageEntry]:
        """Find ROS2 packages by scanning for package.xml files."""
        packages: dict[str, PackageEntry] = {}
        for pkg_xml in self._root.rglob("package.xml"):
            pkg = self._parse_package_xml(pkg_xml)
            if pkg:
                packages[pkg.name] = pkg
        return packages

    def _parse_package_xml(self, path: Path) -> PackageEntry | None:
        """Extract package metadata from a package.xml file."""
        try:
            content = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return None

        name_match = re.search(r"<name>\s*(\S+)\s*</name>", content)
        if not name_match:
            return None
        name = name_match.group(1)

        build_type = "ament_python"
        bt_match = re.search(r"<build_type>\s*(\S+)\s*</build_type>", content)
        if bt_match:
            build_type = bt_match.group(1)

        deps = re.findall(r"<depend>\s*(\S+)\s*</depend>", content)
        exec_deps = re.findall(r"<exec_depend>\s*(\S+)\s*</exec_depend>", content)
        all_deps = sorted(set(deps + exec_deps))

        pkg_dir = path.parent
        rel_path = (
            str(pkg_dir.relative_to(self._root))
            if pkg_dir.is_relative_to(self._root)
            else str(pkg_dir)
        )

        # Discover executables from setup.py or launch files
        executables: list[str] = []
        nodes: list[str] = []
        setup_py = pkg_dir / "setup.py"
        if setup_py.exists():
            nodes = self._parse_setup_py_nodes(setup_py)
            executables.extend(nodes)
        for launch_file in pkg_dir.rglob("*.launch.py"):
            executables.append(str(launch_file.relative_to(pkg_dir)))

        return PackageEntry(
            name=name,
            path=rel_path,
            package_xml=str(path.relative_to(self._root)),
            build_type=build_type,
            dependencies=all_deps,
            executables=executables,
            nodes=nodes,
        )

    @staticmethod
    def _parse_setup_py_nodes(setup_py: Path) -> list[str]:
        """Extract entry-point node names from setup.py."""
        try:
            content = setup_py.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return []
        # Match patterns like: 'node_name = package.module:main'
        return re.findall(r"['\"](\w+)['\"]\s*=\s*['\"]\S+:main['\"]", content)

    # ------------------------------------------------------------------
    # File indexing
    # ------------------------------------------------------------------

    def _index_files(self) -> list[FileEntry]:
        """Walk the workspace and index individual files."""
        entries: list[FileEntry] = []
        for path in self._root.rglob("*"):
            if not path.is_file():
                continue
            if path.suffix not in _INDEXABLE_EXTENSIONS:
                continue
            if path.stat().st_size > self._max_file_bytes:
                continue
            # Skip hidden dirs and common build artifacts
            parts = path.relative_to(self._root).parts
            if any(
                p.startswith(".") or p in ("__pycache__", "build", "install", "log") for p in parts
            ):
                continue

            entry = self._index_file(path)
            if entry:
                entries.append(entry)
        return entries

    def _index_file(self, path: Path) -> FileEntry | None:
        """Index a single file, extracting symbols and metadata."""
        try:
            content = path.read_text(encoding="utf-8", errors="replace")
        except OSError:
            return None

        rel_path = str(path.relative_to(self._root))
        ext = path.suffix
        language = self._ext_to_language(ext)
        entry = FileEntry(
            path=rel_path,
            language=language,
            size_bytes=len(content.encode("utf-8")),
        )

        # Extract symbols / metadata based on file type
        if ext == ".py":
            self._extract_python_metadata(content, entry)
        elif ext == ".xml":
            if "package.xml" in path.name:
                self._extract_package_xml_metadata(content, entry)
            elif path.name.endswith((".urdf", ".xacro")) or "<robot" in content[:500]:
                self._extract_urdf_metadata(content, entry)
            elif ".launch" in path.name or "<launch>" in content[:500]:
                self._extract_launch_metadata(content, entry)
        elif ext in (".yaml", ".yml"):
            self._extract_yaml_metadata(content, entry)

        # Store snippet (first N lines)
        lines = content.splitlines()
        entry.snippet = "\n".join(lines[:_MAX_SNIPPET_LINES])

        return entry

    # ------------------------------------------------------------------
    # Metadata extractors
    # ------------------------------------------------------------------

    @staticmethod
    def _extract_python_metadata(content: str, entry: FileEntry) -> None:
        """Extract topics, services, message types from Python ROS2 nodes."""
        # Class definitions
        entry.symbols = re.findall(r"^class\s+(\w+)", content, re.M)

        # Publishers / Subscriptions
        for m in re.finditer(r"create_publisher\s*\(\s*(\w+),\s*['\"]([^'\"]+)['\"]", content):
            entry.topics.append({"name": m.group(2), "type": m.group(1), "role": "publisher"})

        for m in re.finditer(r"create_subscription\s*\(\s*(\w+),\s*['\"]([^'\"]+)['\"]", content):
            entry.topics.append({"name": m.group(2), "type": m.group(1), "role": "subscriber"})

        # Services
        for m in re.finditer(r"create_service\s*\(\s*(\w+),\s*['\"]([^'\"]+)['\"]", content):
            entry.services.append(m.group(2))

        # Message type imports
        entry.message_types = re.findall(r"from\s+(\w+\.msg)\s+import\s+(\w+)", content)
        entry.message_types += re.findall(r"from\s+(\w+\.srv)\s+import\s+(\w+)", content)

        # ROS2 imports
        entry.dependencies = re.findall(r"from\s+(\w+)\s+import", content)
        entry.dependencies += re.findall(r"import\s+(\w+)", content)

    @staticmethod
    def _extract_package_xml_metadata(content: str, entry: FileEntry) -> None:
        """Extract metadata from package.xml."""
        name = re.search(r"<name>\s*(\S+)\s*</name>", content)
        if name:
            entry.symbols.append(name.group(1))
        entry.dependencies = re.findall(
            r"<(?:exec_)?depend>\s*(\S+)\s*</(?:exec_)?depend>", content
        )

    @staticmethod
    def _extract_urdf_metadata(content: str, entry: FileEntry) -> None:
        """Extract link and joint names from URDF/Xacro."""
        entry.symbols = re.findall(r"<link\s+name=['\"]([^'\"]+)['\"]", content)
        entry.symbols += re.findall(r"<joint\s+name=['\"]([^'\"]+)['\"]", content)

    @staticmethod
    def _extract_launch_metadata(content: str, entry: FileEntry) -> None:
        """Extract node names and packages from launch files."""
        # Python launch files
        entry.symbols = re.findall(r"Node\s*\([^)]*package=['\"]([^'\"]+)['\"]", content)
        entry.symbols += re.findall(r"executable=['\"]([^'\"]+)['\"]", content)
        # XML launch files
        entry.symbols += re.findall(r"<node\s+[^>]*pkg=['\"]([^'\"]+)['\"]", content)
        entry.symbols += re.findall(r"<node\s+[^>]*type=['\"]([^'\"]+)['\"]", content)

    @staticmethod
    def _extract_yaml_metadata(content: str, entry: FileEntry) -> None:
        """Extract top-level YAML keys for indexing."""
        entry.symbols = re.findall(r"^(\w[\w-]*)\s*:", content, re.M)[:50]

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    def _ext_to_language(ext: str) -> str:
        mapping = {
            ".py": "python",
            ".xml": "xml",
            ".yaml": "yaml",
            ".yml": "yaml",
            ".xacro": "xml",
            ".urdf": "xml",
            ".launch": "xml",
            ".md": "markdown",
            ".txt": "plaintext",
            ".cfg": "ini",
        }
        return mapping.get(ext, "plaintext")

    @staticmethod
    def _now() -> str:
        return datetime.now(timezone.utc).isoformat()

    @staticmethod
    def _package_to_dict(pkg: PackageEntry) -> dict[str, Any]:
        return {
            "path": pkg.path,
            "package_xml": pkg.package_xml,
            "build_type": pkg.build_type,
            "dependencies": pkg.dependencies,
            "executables": pkg.executables,
            "nodes": pkg.nodes,
        }

    @staticmethod
    def _file_to_dict(entry: FileEntry) -> dict[str, Any]:
        return {
            "path": entry.path,
            "language": entry.language,
            "size_bytes": entry.size_bytes,
            "symbols": entry.symbols,
            "topics": entry.topics,
            "services": entry.services,
            "message_types": entry.message_types,
            "dependencies": entry.dependencies,
            "snippet": entry.snippet,
        }

    @staticmethod
    def _index_to_dict(idx: Index) -> dict[str, Any]:
        return {
            "version": idx.version,
            "root": idx.root,
            "indexed_at": idx.indexed_at,
            "packages": idx.packages,
            "files": idx.files,
        }
