"""Isaac Sim scene: dual_franka_handoff.

Two Franka arms facing each other with a small cube between them and an
overhead camera. Targets Isaac Sim 4.x.
"""
from __future__ import annotations

from omni.isaac.kit import SimulationApp

SIM_APP = SimulationApp({
    "headless": False,
    "physics_dt": 1.0 / 60.0,
    "rendering_dt": 1.0 / 30.0,
})

import numpy as np
import carb  # noqa: F401

from omni.isaac.core import World
from omni.isaac.core.objects import DynamicCuboid
from omni.isaac.core.utils.stage import add_reference_to_stage
from omni.isaac.core.articulations import Articulation
from omni.isaac.sensor import Camera


def build_scene(world: World) -> None:
    world.scene.add_default_ground_plane()

    add_reference_to_stage(usd_path="/Isaac/Robots/Franka/franka.usd",
                           prim_path="/World/franka_left")
    franka_left = Articulation(prim_path="/World/franka_left",
                               name="franka_left",
                               position=np.array([0.0, 0.4, 0.0]))
    world.scene.add(franka_left)

    add_reference_to_stage(usd_path="/Isaac/Robots/Franka/franka.usd",
                           prim_path="/World/franka_right")
    franka_right = Articulation(prim_path="/World/franka_right",
                                name="franka_right",
                                position=np.array([0.0, -0.4, 0.0]))
    world.scene.add(franka_right)

    world.scene.add(DynamicCuboid(
        prim_path="/World/cube",
        name="cube",
        position=np.array([0.0, 0.0, 0.05]),
        scale=np.array([0.04, 0.04, 0.04]),
        color=np.array([0.9, 0.5, 0.1]),
    ))

    Camera(prim_path="/World/overhead_cam",
           name="overhead_cam",
           position=np.array([0.0, 0.0, 1.2]),
           resolution=(640, 480))


def main() -> None:
    world = World(stage_units_in_meters=1.0)
    build_scene(world)
    world.reset()
    while SIM_APP.is_running():
        world.step(render=True)
    SIM_APP.close()


if __name__ == "__main__":
    main()