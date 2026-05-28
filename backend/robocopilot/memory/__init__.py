"""Project-level memory — per-session, per-user storage.

Stores conversation context, workspace notes, and user preferences
that persist across requests within a session.
"""

from .store import MemoryStore

__all__ = ["MemoryStore"]
