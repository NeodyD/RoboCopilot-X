# MoveIt2 pick-and-place — Franka Panda

A minimal pick-and-place scaffold targeting `panda_arm`.

## Run

```bash
ros2 launch panda_moveit_config move_group.launch.py   # your moveit config
ros2 launch panda_pick_place moveit_task.launch.py
```

Edit `config/pose_targets.yaml` to change waypoints — no rebuild needed.