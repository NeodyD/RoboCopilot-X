"""Tool to write a list of artifacts to the workspace mount."""

from __future__ import annotations

from typing import Any

from robocopilot.config import get_settings

from .base import AgentTool, ToolResult


async def _run(files: list[dict[str, str]], subdir: str | None = None, **_: Any) -> ToolResult:
    root = get_settings().robocopilot_workspace_dir
    root.mkdir(parents=True, exist_ok=True)
    base = root / subdir if subdir else root
    written = 0
    for f in files:
        target = (base / f["path"]).resolve()
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(f.get("content", ""), encoding="utf-8")
        written += 1
    return ToolResult(ok=True, output={"written": written, "root": str(base)})


workspace_write = AgentTool(
    name="workspace_write",
    description="Persist a batch of file artifacts to the user's workspace mount.",
    schema={
        "type": "object",
        "required": ["files"],
        "properties": {
            "files": {"type": "array", "items": {"type": "object"}},
            "subdir": {"type": "string"},
        },
    },
    fn=_run,
)