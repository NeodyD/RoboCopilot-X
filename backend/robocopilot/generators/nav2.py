"""Nav2 behavior tree (BT) generator."""

from __future__ import annotations

from typing import Any, ClassVar

from .base import TEMPLATE_ROOT, GeneratorResult, RoboticsGenerator


class Nav2BTGenerator(RoboticsGenerator):
    name = "nav2_bt"
    template_dir = TEMPLATE_ROOT / "nav2_bt"
    prompt_file = "nav2_bt.system.md"

    DEFAULTS: ClassVar[dict[str, Any]] = {
        "bt_type": "patrol",
        "recovery": True,
        "loop_count": 0,  # 0 = infinite
    }

    def render(self, spec: dict[str, Any]) -> GeneratorResult:
        ctx = {**self.DEFAULTS, **spec}
        ctx.setdefault("waypoints", [])
        pkg = ctx.get("package_name", "nav2_custom_bt")
        result = GeneratorResult()
        result.add(
            f"{pkg}/behavior_trees/{ctx['bt_type']}.xml",
            self._render_template("bt.xml.j2", ctx),
            language="xml",
        )
        result.add(
            f"{pkg}/params/nav2_params.yaml",
            self._render_template("nav2_params.yaml.j2", ctx),
            language="yaml",
        )
        result.add(
            f"{pkg}/launch/nav2_bringup.launch.py",
            self._render_template("launch.py.j2", ctx),
            language="python",
        )
        result.summary = (
            f"Nav2 `{ctx['bt_type']}` behavior tree with {len(ctx['waypoints'])} waypoints."
        )
        return result
