"""Sim-in-the-loop validation tool for the agent loop.

Allows the agent to smoke-test generated code in Gazebo or Isaac Sim
before presenting results to the user.
"""

from __future__ import annotations

from typing import Any

from robocopilot.sim.runner import SimValidationRunner

from .base import AgentTool, ToolResult


async def _run(
    package_path: str,
    backend: str = "none",
    timeout_s: int = 60,
    **_: Any,
) -> ToolResult:
    runner = SimValidationRunner()
    result = await runner.validate_ros2_node(
        package_path, backend=backend, timeout_s=timeout_s,
    )
    return ToolResult(
        ok=result.ok,
        output={
            "backend": result.backend,
            "status": result.status,
            "stdout": result.stdout[:2000],
            "stderr": result.stderr[:2000],
            "duration_s": result.duration_s,
            "details": result.details,
        },
        error=None if result.ok else result.stderr[:500] or result.status,
    )


run_sim_validation = AgentTool(
    name="run_sim_validation",
    description=(
        "Run a simulation smoke test on a generated ROS2 package. "
        "Supports backends: 'gazebo' (Gazebo Fortress), 'isaac' (Isaac Sim), "
        "or 'none' (static syntax check only). Returns pass/fail with diagnostics."
    ),
    schema={
        "type": "object",
        "required": ["package_path"],
        "properties": {
            "package_path": {
                "type": "string",
                "description": "Relative path under workspace to the ROS2 package",
            },
            "backend": {
                "type": "string",
                "enum": ["gazebo", "isaac", "none"],
                "default": "none",
                "description": "Simulation backend to use",
            },
            "timeout_s": {
                "type": "integer",
                "default": 60,
                "description": "Timeout in seconds",
            },
        },
    },
    fn=_run,
)