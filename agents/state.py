"""Shared state object passed between LangGraph nodes.

We keep the state minimal and explicit. LangGraph requires the state class
to be a ``TypedDict`` (or a dataclass with ``add_messages`` reducer when
using message history). For our use-case a typed dict is enough.
"""

from __future__ import annotations

from typing import Annotated, Any, TypedDict

from langgraph.graph.message import add_messages


class PlanStep(TypedDict):
    tool: str            # registered tool name (e.g. "generate_ros2_node")
    args: dict[str, Any]
    reason: str


class ToolCallResult(TypedDict):
    tool: str
    ok: bool
    output: dict[str, Any]
    error: str | None


class AgentState(TypedDict, total=False):
    # Conversation history with reducer for streaming-friendly appends
    messages: Annotated[list[dict[str, Any]], add_messages]
    user_request: str
    plan: list[PlanStep]
    tool_results: list[ToolCallResult]
    critique: str
    iteration: int
    max_iterations: int
    final_summary: str