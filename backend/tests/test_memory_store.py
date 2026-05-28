"""Test the project-level memory store."""

from pathlib import Path

import pytest

from robocopilot.memory.store import MemoryStore


@pytest.fixture
def store(tmp_path: Path) -> MemoryStore:
    return MemoryStore(workspace_dir=tmp_path)


def test_session_set_get(store: MemoryStore) -> None:
    store.set_session("user_intent", "subscribe to /scan")
    assert store.get_session("user_intent") == "subscribe to /scan"


def test_session_missing_key(store: MemoryStore) -> None:
    assert store.get_session("nonexistent") is None
    assert store.get_session("nonexistent", "default") == "default"


def test_session_list(store: MemoryStore) -> None:
    store.set_session("k1", "v1")
    store.set_session("k2", "v2")
    entries = store.list_session()
    assert "k1" in entries
    assert "k2" in entries


def test_session_clear(store: MemoryStore) -> None:
    store.set_session("k1", "v1")
    store.clear_session()
    assert store.get_session("k1") is None


def test_project_set_get(store: MemoryStore) -> None:
    store.set_project("robot_type", "differential_drive")
    assert store.get_project("robot_type") == "differential_drive"


def test_project_persists_to_disk(store: MemoryStore) -> None:
    store.set_project("key1", "value1")
    # Re-create store from same dir
    store2 = MemoryStore(workspace_dir=store._workspace_dir)
    assert store2.get_project("key1") == "value1"


def test_project_delete(store: MemoryStore) -> None:
    store.set_project("temp", "data")
    assert store.delete_project("temp") is True
    assert store.get_project("temp") is None
    assert store.delete_project("nonexistent") is False


def test_preferences(store: MemoryStore) -> None:
    store.set_preference("theme", "dark")
    assert store.get_preference("theme") == "dark"
    assert store.get_preference("missing", "default") == "default"


def test_preferences_persist(store: MemoryStore) -> None:
    store.set_preference("lang", "en")
    store2 = MemoryStore(workspace_dir=store._workspace_dir)
    assert store2.get_preference("lang") == "en"
