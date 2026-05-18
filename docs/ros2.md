# ROS2 Generators

Reference for the ROS2-family generators: `ros2_node`, `moveit2`, `nav2_bt`,
and `urdf`.

## ROS2 Node Generator

**Endpoint:** `POST /api/v1/generate/ros2_node`

Generates a complete `ament_python` package:

```
<pkg>/
├── package.xml
├── setup.py
├── setup.cfg
├── README.md
├── <pkg>/
│   ├── __init__.py
│   └── <node>.py
├── launch/
│   └── <node>.launch.py
└── resource/
    └── <pkg>
```

The generator supports `publisher`, `subscriber`, and `pubsub` kinds.
QoS profiles supported: `default`, `sensor_data`, `reliable`, `best_effort`.

**Tip:** mention the *message type* explicitly for best results
(`sensor_msgs/msg/LaserScan`, not just "LaserScan").

## MoveIt2 Task Generator

**Endpoint:** `POST /api/v1/generate/moveit2`

Generates a `pymoveit2`-based task. Built-in task types: `pick_and_place`,
`cartesian_path`, `joint_goal`.

Required runtime deps in your workspace:

```bash
pip install pymoveit2
sudo apt install ros-humble-moveit
```

You also need a `<robot>_moveit_config` package providing `move_group`.

## Nav2 BT Generator

**Endpoint:** `POST /api/v1/generate/nav2_bt`

Produces a Nav2 behavior tree XML, a `nav2_params.yaml` override, and a
bringup launch file. Built-in BT types: `patrol`, `dock`, `explore`,
`recovery_only`.

Drop the generated `params/nav2_params.yaml` into your `nav2_bringup`
parameter overlay.

## URDF Assistant

**Endpoint:** `POST /api/v1/generate/urdf`

Produces a single `.urdf.xacro` (or plain `.urdf`) file. The generator
performs basic inertia sanity (mass-proportional default).

For more advanced features (Gazebo plugins, transmissions, mimic joints),
edit the spec and re-run.

## Tips & gotchas

- Generated nodes use `MultiThreadedExecutor` only when the spec includes
  service or action calls. Pure timer/sub nodes use the default single
  executor.
- `sensor_data` QoS is auto-selected for `LaserScan`, `Image`,
  `PointCloud2`, `Imu`.
- For `colcon build` errors, run `make test-backend` to ensure the template
  renderer is current — most build failures come from outdated spec keys.