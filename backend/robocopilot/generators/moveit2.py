"""MoveIt2 task scaffold generator.

Produces a MoveIt2 task skeleton including:

- ``<pkg>/moveit_task.py``           — MoveGroup interface usage
- ``<pkg>/pose_targets.yaml``        — declarative target poses
- ``launch/moveit_task.launch.py``   — launches move_group + the task node
- ``README.md``                      — task overview
"""

from __future__ import annotations

from typing import Any, ClassVar

from .base import TEMPLATE_ROOT, GeneratorResult, RoboticsGenerator


class MoveIt2Generator(RoboticsGenerator):
    name = "moveit2_task"
    template_dir = TEMPLATE_ROOT / "moveit2_task"
    prompt_file = "moveit2_task.system.md"

    DEFAULTS: ClassVar[dict[str, Any]] = {
        "planning_group": "manipulator",
        "end_effector": "gripper",
        "planner_id": "RRTConnectkConfigDefault",
        "velocity_scaling": 0.3,
        "acceleration_scaling": 0.3,
    }

    def render(self, spec: dict[str, Any]) -> GeneratorResult:
        ctx = {**self.DEFAULTS, **spec}
        ctx.setdefault("targets", [])
        ctx.setdefault("task_type", "pick_and_place")
        pkg = ctx["package_name"]
        result = GeneratorResult()
        result.add(
            f"{pkg}/{pkg}/moveit_task.py",
            self._render_template("moveit_task.py.j2", ctx),
            language="python",
        )
        result.add(
            f"{pkg}/config/pose_targets.yaml",
            self._render_template("pose_targets.yaml.j2", ctx),
            language="yaml",
        )
        result.add(
            f"{pkg}/launch/moveit_task.launch.py",
            self._render_template("launch.py.j2", ctx),
            language="python",
        )
        result.add(
            f"{pkg}/README.md",
            self._render_template("README.md.j2", ctx),
            language="markdown",
        )
        result.summary = f"MoveIt2 `{ctx['task_type']}` task for group `{ctx['planning_group']}`."
        return result
