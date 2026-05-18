"""Tool protocol used by the agent executor.

A tool is just an async callable with a name, a human-readable description,
and a JSON schema describing its arguments (used both for LLM tool-calling
and for runtime validation).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Awaitable, Callable


@dataclass(slots=True)
class ToolResult:
    ok: bool
    output: dict[str, Any] = field(default_factory=dict)
    error: str | None = None


ToolFn = Callable[..., Awaitable[ToolResult]]


@dataclass(slots=True)
class AgentTool:
    """A registered agent tool."""

    name: str
    description: str
    schema: dict[str, Any]   # JSON schema for arguments
    fn: ToolFn

    async def run(self, **kwargs: Any) -> ToolResult:
        try:
            return await self.fn(**kwargs)
        except Exception as exc:  # noqa: BLE001 — surfaced to agent loop
            return ToolResult(ok=False, error=f"{type(exc).__name__}: {exc}")