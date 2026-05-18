# Examples

Realistic, end-to-end robotics examples produced by RoboCopilot-X. Each one
contains a `prompt.md` (what we asked) and the artifacts that came back.

## Contents

| Directory                            | What it shows |
|--------------------------------------|---------------|
| `ros2_laserscan_subscriber/`         | A LaserScan subscriber that logs the closest range. |
| `moveit_pick_place/`                 | A Franka panda pick-and-place skeleton. |
| `nav2_patrol/`                       | A 4-room office patrol BT with recovery. |
| `isaac_dual_arm_scene/`              | Dual-Franka Isaac Sim scene for hand-off experiments. |

## Reproducing

```bash
cd robocopilot-x
make up
# Open http://localhost:3000 → Workspace → ROS2 Node
# Paste the prompt from the example's prompt.md
# Compare the artifacts to the ones in this directory.
```

The artifacts here were generated with `gpt-4o-mini` at temperature 0.2.