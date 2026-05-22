"""Test the workspace RAG indexer and retriever."""

import json
import tempfile
from pathlib import Path

import pytest

from robocopilot.rag.indexer import WorkspaceIndexer
from robocopilot.rag.retriever import WorkspaceRetriever


@pytest.fixture
def sample_workspace(tmp_path: Path) -> Path:
    """Create a minimal ROS2 workspace for testing."""
    pkg_dir = tmp_path / "demo_pkg"
    pkg_dir.mkdir()

    # package.xml
    (pkg_dir / "package.xml").write_text(
        '<?xml version="1.0"?>\n'
        '<package format="3">\n'
        '  <name>demo_pkg</name>\n'
        '  <version>0.0.1</version>\n'
        '  <depend>rclpy</depend>\n'
        '  <exec_depend>sensor_msgs</exec_depend>\n'
        '</package>\n'
    )

    # setup.py
    (pkg_dir / "setup.py").write_text(
        "from setuptools import setup\n"
        "setup(\n"
        "    name='demo_pkg',\n"
        "    entry_points={'console_scripts': ['laser_listener = demo_pkg.laser_listener:main']},\n"
        ")\n"
    )

    # Python module
    mod_dir = pkg_dir / "demo_pkg"
    mod_dir.mkdir()
    (mod_dir / "__init__.py").write_text("")
    (mod_dir / "laser_listener.py").write_text(
        "import rclpy\n"
        "from rclpy.node import Node\n"
        "from sensor_msgs.msg import LaserScan\n"
        "\n"
        "class LaserListener(Node):\n"
        "    def __init__(self):\n"
        "        super().__init__('laser_listener')\n"
        "        self._sub = self.create_subscription(\n"
        "            LaserScan, '/scan', self._on_msg, 10\n"
        "        )\n"
        "    def _on_msg(self, msg):\n"
        "        pass\n"
    )

    return tmp_path


def test_indexer_discovers_packages(sample_workspace: Path) -> None:
    indexer = WorkspaceIndexer(sample_workspace)
    idx = indexer.build_index()
    assert "demo_pkg" in idx.packages
    pkg = idx.packages["demo_pkg"]
    assert pkg["build_type"] == "ament_python"
    assert "rclpy" in pkg["dependencies"]


def test_indexer_extracts_topics(sample_workspace: Path) -> None:
    indexer = WorkspaceIndexer(sample_workspace)
    idx = indexer.build_index()
    laser_file = next(f for f in idx.files if "laser_listener" in f["path"])
    assert any(t["name"] == "/scan" for t in laser_file["topics"])
    assert any(t["role"] == "subscriber" for t in laser_file["topics"])


def test_indexer_extracts_symbols(sample_workspace: Path) -> None:
    indexer = WorkspaceIndexer(sample_workspace)
    idx = indexer.build_index()
    laser_file = next(f for f in idx.files if "laser_listener" in f["path"])
    assert "LaserListener" in laser_file["symbols"]


def test_indexer_json_roundtrip(sample_workspace: Path) -> None:
    indexer = WorkspaceIndexer(sample_workspace)
    json_str = indexer.build_index_json()
    data = json.loads(json_str)
    assert data["version"] == 1
    assert "demo_pkg" in data["packages"]


def test_retriever_search_by_topic(sample_workspace: Path) -> None:
    retriever = WorkspaceRetriever(sample_workspace)
    results = retriever.search("/scan")
    assert len(results) > 0
    assert any("laser_listener" in r.path for r in results)


def test_retriever_search_by_symbol(sample_workspace: Path) -> None:
    retriever = WorkspaceRetriever(sample_workspace)
    results = retriever.search("LaserListener")
    assert len(results) > 0


def test_retriever_package_context(sample_workspace: Path) -> None:
    retriever = WorkspaceRetriever(sample_workspace)
    ctx = retriever.get_package_context("demo_pkg")
    assert ctx["found"] is True
    assert len(ctx["files"]) > 0


def test_retriever_empty_workspace(tmp_path: Path) -> None:
    retriever = WorkspaceRetriever(tmp_path)
    results = retriever.search("anything")
    assert results == []