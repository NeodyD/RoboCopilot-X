"""URDF / Xacro snippet generator."""

from __future__ import annotations

from typing import Any, ClassVar

from .base import TEMPLATE_ROOT, GeneratorResult, RoboticsGenerator


class URDFGenerator(RoboticsGenerator):
    name = "urdf"
    template_dir = TEMPLATE_ROOT / "urdf"
    prompt_file = "urdf.system.md"

    DEFAULTS: ClassVar[dict[str, Any]] = {
        "robot_name": "my_robot",
        "use_xacro": True,
    }

    def render(self, spec: dict[str, Any]) -> GeneratorResult:
        ctx = {**self.DEFAULTS, **spec}
        ctx.setdefault("links", [])
        ctx.setdefault("joints", [])

        ext = "urdf.xacro" if ctx["use_xacro"] else "urdf"
        result = GeneratorResult()
        result.add(
            f"description/{ctx['robot_name']}.{ext}",
            self._render_template("robot.urdf.xacro.j2", ctx),
            language="xml",
        )
        result.summary = (
            f"URDF for `{ctx['robot_name']}` with {len(ctx['links'])} links, "
            f"{len(ctx['joints'])} joints."
        )
        return result
