"""In-memory and file-backed memory store for per-session / per-user context.

The store supports:
    - **Session memory**: Short-lived context for a single conversation.
      Cleared when the session ends.
    - **Project memory**: Longer-lived notes about the workspace,
      persisted to disk under the workspace directory.
    - **User preferences**: Key-value pairs for user-specific settings.

Storage layout::

    $WORKSPACE/.robocopilot/
    ├── memory.json        — project-level notes
    └── preferences.json   — user preferences

In-memory state is backed by a simple dict. File-backed state is read
on first access and written on every mutation.
"""

from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path
from typing import Any

from ..config import get_settings
from ..logging import get_logger

log = get_logger("memory.store")

_MEMORY_DIR = ".robocopilot"


class MemoryStore:
    """Per-session and per-project memory store."""

    def __init__(self, workspace_dir: Path | None = None) -> None:
        settings = get_settings()
        self._workspace_dir = workspace_dir or settings.robocopilot_workspace_dir
        self._memory_dir = self._workspace_dir / _MEMORY_DIR
        self._session: dict[str, Any] = {}
        self._project_cache: dict[str, Any] | None = None
        self._prefs_cache: dict[str, Any] | None = None

    # ------------------------------------------------------------------
    # Session memory (in-memory, cleared on restart)
    # ------------------------------------------------------------------

    def set_session(self, key: str, value: Any) -> None:
        """Store a value in session memory."""
        self._session[key] = {
            "value": value,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }

    def get_session(self, key: str, default: Any = None) -> Any:
        """Retrieve a value from session memory."""
        entry = self._session.get(key)
        return entry["value"] if entry else default

    def list_session(self) -> dict[str, Any]:
        """List all session memory entries."""
        return dict(self._session)

    def clear_session(self) -> None:
        """Clear all session memory."""
        self._session.clear()

    # ------------------------------------------------------------------
    # Project memory (file-backed, persists across restarts)
    # ------------------------------------------------------------------

    def set_project(self, key: str, value: Any) -> None:
        """Store a value in project memory (persisted to disk)."""
        data = self._load_project()
        data[key] = {
            "value": value,
            "updated_at": datetime.now(timezone.utc).isoformat(),
        }
        self._save_project(data)
        self._project_cache = data

    def get_project(self, key: str, default: Any = None) -> Any:
        """Retrieve a value from project memory."""
        data = self._load_project()
        entry = data.get(key)
        return entry["value"] if entry else default

    def list_project(self) -> dict[str, Any]:
        """List all project memory entries."""
        return self._load_project()

    def delete_project(self, key: str) -> bool:
        """Delete a key from project memory. Returns True if the key existed."""
        data = self._load_project()
        if key in data:
            del data[key]
            self._save_project(data)
            self._project_cache = data
            return True
        return False

    # ------------------------------------------------------------------
    # User preferences (file-backed)
    # ------------------------------------------------------------------

    def set_preference(self, key: str, value: Any) -> None:
        """Store a user preference."""
        data = self._load_preferences()
        data[key] = value
        self._save_preferences(data)
        self._prefs_cache = data

    def get_preference(self, key: str, default: Any = None) -> Any:
        """Retrieve a user preference."""
        data = self._load_preferences()
        return data.get(key, default)

    def list_preferences(self) -> dict[str, Any]:
        """List all user preferences."""
        return self._load_preferences()

    # ------------------------------------------------------------------
    # File I/O
    # ------------------------------------------------------------------

    def _ensure_dir(self) -> None:
        self._memory_dir.mkdir(parents=True, exist_ok=True)

    def _load_project(self) -> dict[str, Any]:
        if self._project_cache is not None:
            return self._project_cache
        path = self._memory_dir / "memory.json"
        if path.exists():
            try:
                self._project_cache = json.loads(path.read_text(encoding="utf-8"))
                return self._project_cache  # type: ignore[return-value]
            except (json.JSONDecodeError, OSError):
                log.warning("Corrupted memory.json, starting fresh")
        self._project_cache = {}
        return self._project_cache

    def _save_project(self, data: dict[str, Any]) -> None:
        self._ensure_dir()
        path = self._memory_dir / "memory.json"
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")

    def _load_preferences(self) -> dict[str, Any]:
        if self._prefs_cache is not None:
            return self._prefs_cache
        path = self._memory_dir / "preferences.json"
        if path.exists():
            try:
                self._prefs_cache = json.loads(path.read_text(encoding="utf-8"))
                return self._prefs_cache  # type: ignore[return-value]
            except (json.JSONDecodeError, OSError):
                log.warning("Corrupted preferences.json, starting fresh")
        self._prefs_cache = {}
        return self._prefs_cache

    def _save_preferences(self, data: dict[str, Any]) -> None:
        self._ensure_dir()
        path = self._memory_dir / "preferences.json"
        path.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
