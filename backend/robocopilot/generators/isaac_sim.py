"""Isaac Sim scene scaffold generator."""

from __future__ import annotations

from typing import Any, ClassVar

from .base import ISAAC_TEMPLATE_ROOT, GeneratorResult, RoboticsGenerator


class IsaacSceneGenerator(RoboticsGenerator):
    name = "isaac_scene"
    template_dir = ISAAC_TEMPLATE_ROOT / "scene"
    prompt_file = "isaac_scene.system.md"

    DEFAULTS: ClassVar[dict[str, Any]] = {
        "physics_dt": 1.0 / 60.0,
        "rendering_dt": 1.0 / 30.0,
        "headless": False,
        "scene_name": "default_scene",
    }

    def render(self, spec: dict[str, Any]) -> GeneratorResult:
        ctx = {**self.DEFAULTS, **spec}
        ctx.setdefault("robots", [])
        ctx.setdefault("sensors", [])
        ctx.setdefault("props", [])
        result = GeneratorResult()
        result.add(
            f"isaac/{ctx['scene_name']}/scene.py",
            self._render_template("scene.py.j2", ctx),
            language="python",
        )
        result.add(
            f"isaac/{ctx['scene_name']}/run.sh",
            self._render_template("run.sh.j2", ctx),
            language="bash",
        )
        result.summary = (
            f"Isaac Sim scene `{ctx['scene_name']}` with {len(ctx['robots'])} robots, "
            f"{len(ctx['sensors'])} sensors."
        )
        return result
