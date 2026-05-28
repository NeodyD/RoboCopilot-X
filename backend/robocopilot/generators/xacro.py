"""First-class Xacro generator — full Xacro support with macros, properties, transmissions.

v0.2 feature: extends the basic URDF generator with:
    - xacro:property declarations
    - xacro:macro definitions (e.g., wheel macros)
    - xacro:include directives
    - transmission blocks
    - Gazebo plugin blocks
"""

from __future__ import annotations

from typing import Any, ClassVar

from .base import TEMPLATE_ROOT, GeneratorResult, RoboticsGenerator


class XacroGenerator(RoboticsGenerator):
    """Generate a first-class Xacro file with macros, properties, and transmissions."""

    name = "xacro"
    template_dir = TEMPLATE_ROOT / "xacro"
    prompt_file = "xacro.system.md"

    DEFAULTS: ClassVar[dict[str, Any]] = {
        "robot_name": "my_robot",
    }

    def render(self, spec: dict[str, Any]) -> GeneratorResult:
        ctx = {**self.DEFAULTS, **spec}
        ctx.setdefault("links", [])
        ctx.setdefault("joints", [])
        ctx.setdefault("includes", [])
        ctx.setdefault("properties", [])
        ctx.setdefault("macros", [])
        ctx.setdefault("transmissions", [])
        ctx.setdefault("gazebo_plugins", [])

        filename = ctx.get("filename", ctx["robot_name"])
        result = GeneratorResult()
        result.add(
            f"description/{filename}.urdf.xacro",
            self._render_template("robot.xacro.j2", ctx),
            language="xml",
        )
        result.summary = (
            f"Xacro for `{ctx['robot_name']}`: "
            f"{len(ctx['links'])} links, {len(ctx['joints'])} joints, "
            f"{len(ctx['macros'])} macros, {len(ctx['properties'])} properties, "
            f"{len(ctx['transmissions'])} transmissions."
        )
        if ctx["gazebo_plugins"]:
            result.notes.append(f"Includes {len(ctx['gazebo_plugins'])} Gazebo plugin(s)")
        if ctx["macros"]:
            result.notes.append(
                f"Defines {len(ctx['macros'])} xacro macro(s): {', '.join(m['name'] for m in ctx['macros'])}"
            )
        return result
