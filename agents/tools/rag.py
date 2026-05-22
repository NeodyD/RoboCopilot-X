"""RAG search tool for the agent loop.

Allows the agent to search the user's workspace for relevant context
before generating code, enabling workspace-aware code generation.
"""

from __future__ import annotations

from typing import Any

from robocopilot.config import get_settings
from robocopilot.rag.retriever import WorkspaceRetriever

from .base import AgentTool, ToolResult

# Lazy singleton
_retriever: WorkspaceRetriever | None = None


def _get_retriever() -> WorkspaceRetriever:
    global _retriever
    if _retriever is None:
        settings = get_settings()
        _retriever = WorkspaceRetriever(settings.robocopilot_workspace_dir)
    return _retriever


async def _run(query: str, top_k: int = 5, **_: Any) -> ToolResult:
    retriever = _get_retriever()
    results = retriever.search(query, top_k=top_k)
    if not results:
        return ToolResult(
            ok=True,
            output={"results": [], "message": "No matching files found. The workspace may be empty or not indexed."},
        )
    output_results = []
    for r in results:
        output_results.append({
            "path": r.path,
            "language": r.language,
            "score": round(r.score, 3),
            "match_type": r.match_type,
            "matched_text": r.matched_text,
            "snippet": r.snippet[:500],  # truncate for agent context
            "topics": r.topics,
            "symbols": r.symbols[:10],
        })
    return ToolResult(
        ok=True,
        output={"results": output_results, "count": len(output_results)},
    )


workspace_rag_search = AgentTool(
    name="workspace_rag_search",
    description=(
        "Search the user's ROS2 workspace for relevant files, topics, or symbols. "
        "Use this before generating code to understand existing packages, topics, "
        "and message types in the workspace. Returns ranked search results with "
        "file snippets and metadata."
    ),
    schema={
        "type": "object",
        "required": ["query"],
        "properties": {
            "query": {
                "type": "string",
                "description": "Search query: topic name, package name, message type, or keyword",
            },
            "top_k": {
                "type": "integer",
                "default": 5,
                "description": "Maximum number of results to return",
            },
        },
    },
    fn=_run,
)