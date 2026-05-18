"""Lightweight ROS2 lint stub.

This is a heuristic, *non-rosdep* lint that scans Python node files for
common mistakes. A real `ament_lint` integration ships in v0.2.
"""

from __future__ import annotations

import re
from typing import Any

from .base import AgentTool, ToolResult


_PATTERNS = [
    (r"Node\.__init__\(self,\s*['\"]\w+['\"]\)", "OK: Node constructor parameter present.", "info"),
    (r"create_subscription\(", "Found subscription.", "info"),
    (r"qos_profile=\s*\d+\b", "Hard-coded QoS depth — consider QoSProfile.", "warn"),
    (r"\brclpy\.spin\(", "Blocking spin() — consider MultiThreadedExecutor.", "warn"),
    (r"^\s*print\(", "Use self.get_logger() instead of print().", "warn"),
    (r"time\.sleep\(", "Avoid blocking time.sleep() inside callbacks.", "warn"),
]


async def _run(files: list[dict[str, str]] | None = None, **_: Any) -> ToolResult:
    if not files:
        return ToolResult(ok=False, error="No files provided")
    findings: list[dict[str, Any]] = []
    for f in files:
        path = f.get("path", "?")
        content = f.get("content", "")
        if not path.endswith(".py"):
            continue
        for pat, msg, level in _PATTERNS:
            for m in re.finditer(pat, content, re.M):
                findings.append({
                    "path": path,
                    "line": content[: m.start()].count("\n") + 1,
                    "level": level,
                    "message": msg,
                })
    return ToolResult(ok=True, output={"findings": findings, "count": len(findings)})


ros2_lint = AgentTool(
    name="ros2_lint",
    description="Heuristic ROS2 Python lint. Returns a list of findings (level=info|warn).",
    schema={
        "type": "object",
        "required": ["files"],
        "properties": {
            "files": {
                "type": "array",
                "items": {
                    "type": "object",
                    "required": ["path", "content"],
                    "properties": {
                        "path": {"type": "string"},
                        "content": {"type": "string"},
                    },
                },
            }
        },
    },
    fn=_run,
)