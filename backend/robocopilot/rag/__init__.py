"""RAG (Retrieval-Augmented Generation) over user-uploaded ROS2 workspaces.

Provides:
    - :mod:`robocopilot.rag.indexer`  — parse & index workspace files
    - :mod:`robocopilot.rag.retriever` — keyword / semantic search over the index
"""

from .indexer import WorkspaceIndexer
from .retriever import WorkspaceRetriever

__all__ = ["WorkspaceIndexer", "WorkspaceRetriever"]
