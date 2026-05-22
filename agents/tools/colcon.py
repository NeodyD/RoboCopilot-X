"""colcon build tool for the agent loop.

Runs ``colcon build`` on a generated ROS2 package and, on failure,
attempts auto-repair by analyzing the error output and suggesting fixes.
"""

from __future__ import annotations

import asyncio
import os
import time
from pathlib import Path
from typing import Any

from robocopilot.config import get_settings

from .base import AgentTool, ToolResult


async def _run(
    package_name: str,
    workspace_subdir: str | None = None,
    timeout_s: int = 120,
    **_: Any,
) -> ToolResult:
    settings = get_settings()
    ws_dir = settings.robocopilot_workspace_dir
    if workspace_subdir:
        ws_dir = ws_dir / workspace_subdir

    if not ws_dir.exists():
        return ToolResult(ok=False, error=f"Workspace directory not found: {ws_dir}")

    # Run colcon build
    t0 = time.perf_counter()
    try:
        proc = await asyncio.create_subprocess_exec(
            "colcon", "build", "--packages-select", package_name,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=str(ws_dir),
        )
        stdout, stderr = await asyncio.wait_for(proc.communicate(), timeout=timeout_s)
        duration_s = time.perf_counter() - t0
    except asyncio.TimeoutError:
        return ToolResult(ok=False, error=f"colcon build timed out after {timeout_s}s")
    except FileNotFoundError:
        return ToolResult(ok=False, error="colcon not found on PATH")

    stdout_str = stdout.decode(errors="replace")
    stderr_str = stderr.decode(errors="replace")

    if proc.returncode == 0:
        return ToolResult(
            ok=True,
            output={
                "returncode": 0,
                "stdout": stdout_str[:3000],
                "duration_s": duration_s,
                "summary": f"colcon build succeeded for {package_name} in {duration_s:.1f}s",
            },
        )

    # Parse errors for auto-repair suggestions
    errors = _parse_build_errors(stderr_str)
    return ToolResult(
        ok=False,
        output={
            "returncode": proc.returncode,
            "stdout": stdout_str[:3000],
            "stderr": stderr_str[:3000],
            "duration_s": duration_s,
            "errors": errors,
            "repair_hints": _generate_repair_hints(errors),
        },
        error=f"colcon build failed with {len(errors)} error(s)",
    )


def _parse_build_errors(stderr: str) -> list[dict[str, Any]]:
    """Parse colcon build error output into structured errors."""
    import re
    errors = []
    # Match common Python error patterns
    for m in re.finditer(r"(\S+\.py):(\d+):\s*(.+)", stderr):
        errors.append({"file": m.group(1), "line": int(m.group(2)), "message": m.group(3)})
    # Match CMake/config errors
    for m in re.finditer(r"CMake Error at (.+):(\d+) \((.+)\)", stderr):
        errors.append({"file": m.group(1), "line": int(m.group(2)), "message": m.group(3)})
    if not errors:
        # Fallback: first 5 non-empty lines
        for line in stderr.splitlines()[:5]:
            if line.strip():
                errors.append({"message": line.strip()})
    return errors


def _generate_repair_hints(errors: list[dict[str, Any]]) -> list[str]:
    """Generate repair hints based on parsed errors."""
    hints = []
    for err in errors[:5]:
        msg = err.get("message", "").lower()
        if "modulenotfound" in msg or "importerror" in msg:
            hints.append("Missing dependency — add it to package.xml <depend> and setup.py install_requires")
        elif "syntaxerror" in msg:
            hints.append("Syntax error — check the generated Python file for template rendering issues")
        elif "indentationerror" in msg:
            hints.append("Indentation error — likely a Jinja2 template whitespace issue")
        elif "nomodule" in msg:
            hints.append("Module not found — ensure the package entry point is correctly configured in setup.py")
        elif "cmake" in msg:
            hints.append("CMake error — check package.xml build_type and dependencies")
    return hints or ["Review the build errors above and fix the generated source files"]


run_colcon_build = AgentTool(
    name="run_colcon_build",
    description=(
        "Run colcon build on a generated ROS2 package. On failure, parses errors "
        "and provides auto-repair hints. Use after generating code to verify it builds."
    ),
    schema={
        "type": "object",
        "required": ["package_name"],
        "properties": {
            "package_name": {"type": "string", "description": "ROS2 package name to build"},
            "workspace_subdir": {"type": "string", "description": "Optional subdirectory under workspace root"},
            "timeout_s": {"type": "integer", "default": 120, "description": "Build timeout in seconds"},
        },
    },
    fn=_run,
)