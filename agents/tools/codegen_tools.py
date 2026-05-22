"""Thin wrappers around the backend generators, exposed as agent tools."""

from __future__ import annotations

from typing import Any

from robocopilot.generators import (
    IsaacSceneGenerator,
    MoveIt2Generator,
    Nav2BTGenerator,
    ROS2NodeGenerator,
    URDFGenerator,
    XacroGenerator,
)

from .base import AgentTool, ToolResult


def _common_schema(extra: dict[str, Any] | None = None) -> dict[str, Any]:
    schema = {
        "type": "object",
        "required": ["prompt"],
        "properties": {
            "prompt": {"type": "string", "description": "Natural-language request"},
            "options": {"type": "object", "default": {}},
        },
    }
    if extra:
        schema["properties"].update(extra)
    return schema


async def _run_gen(generator_cls: type, prompt: str, options: dict[str, Any] | None = None) -> ToolResult:
    gen = generator_cls()
    result = await gen.run(prompt, options or {})
    return ToolResult(
        ok=True,
        output={
            "artifacts": result.artifacts,
            "summary": result.summary,
            "notes": result.notes,
        },
    )


async def _ros2_node(prompt: str, options: dict[str, Any] | None = None) -> ToolResult:
    return await _run_gen(ROS2NodeGenerator, prompt, options)


async def _moveit2(prompt: str, options: dict[str, Any] | None = None) -> ToolResult:
    return await _run_gen(MoveIt2Generator, prompt, options)


async def _nav2(prompt: str, options: dict[str, Any] | None = None) -> ToolResult:
    return await _run_gen(Nav2BTGenerator, prompt, options)


async def _urdf(prompt: str, options: dict[str, Any] | None = None) -> ToolResult:
    return await _run_gen(URDFGenerator, prompt, options)


async def _isaac(prompt: str, options: dict[str, Any] | None = None) -> ToolResult:
    return await _run_gen(IsaacSceneGenerator, prompt, options)


async def _xacro(prompt: str, options: dict[str, Any] | None = None) -> ToolResult:
    return await _run_gen(XacroGenerator, prompt, options)


generate_ros2_node = AgentTool(
    name="generate_ros2_node",
    description="Generate a complete ROS2 ament_python package (publisher / subscriber / both).",
    schema=_common_schema(),
    fn=_ros2_node,
)
generate_moveit2_task = AgentTool(
    name="generate_moveit2_task",
    description="Generate a MoveIt2 task skeleton (pick & place, Cartesian, etc).",
    schema=_common_schema(),
    fn=_moveit2,
)
generate_nav2_bt = AgentTool(
    name="generate_nav2_bt",
    description="Generate a Nav2 behavior tree XML (patrol, dock, recovery, ...).",
    schema=_common_schema(),
    fn=_nav2,
)
generate_urdf = AgentTool(
    name="generate_urdf",
    description="Generate a URDF/Xacro description from a natural-language description.",
    schema=_common_schema(),
    fn=_urdf,
)
generate_isaac_scene = AgentTool(
    name="generate_isaac_scene",
    description="Generate an Isaac Sim Python scene scaffold with robots / sensors / props.",
    schema=_common_schema(),
    fn=_isaac,
)
generate_xacro = AgentTool(
    name="generate_xacro",
    description=(
        "Generate a first-class Xacro file with macros, properties, transmissions, "
        "and Gazebo plugins. Use this over generate_urdf when you need xacro:macro, "
        "xacro:property, or transmission blocks."
    ),
    schema=_common_schema(),
    fn=_xacro,
)