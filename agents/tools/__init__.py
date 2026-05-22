"""Tool registry for the RoboCopilot-X agent.

Each tool implements :class:`AgentTool`. The registry is consulted by the
``Executor`` node when running a plan step.
"""

from __future__ import annotations

from .base import AgentTool, ToolResult
from .codegen_tools import (
    generate_isaac_scene,
    generate_moveit2_task,
    generate_nav2_bt,
    generate_ros2_node,
    generate_urdf,
    generate_xacro,
)
from .lint import ros2_lint
from .rag import workspace_rag_search
from .sim_validation import run_sim_validation
from .colcon import run_colcon_build
from .workspace import workspace_write

REGISTRY: dict[str, AgentTool] = {
    t.name: t
    for t in (
        generate_ros2_node,
        generate_moveit2_task,
        generate_nav2_bt,
        generate_urdf,
        generate_isaac_scene,
        generate_xacro,
        workspace_write,
        workspace_rag_search,
        run_sim_validation,
        run_colcon_build,
        ros2_lint,
    )
}

__all__ = ["AgentTool", "ToolResult", "REGISTRY"]