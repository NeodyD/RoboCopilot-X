# ROS2 Templates

Jinja2 templates used by the deterministic codegen layer. Each subdirectory
corresponds to one generator:

```
ros_templates/
├── ros2_node/          # ament_python package (publisher/subscriber/pubsub)
├── moveit2_task/       # MoveIt2 task scaffold
├── nav2_bt/            # Nav2 behavior trees and params
└── urdf/               # URDF/Xacro robot descriptions
```

Templates are *.j2 files and may freely use Jinja2 control flow. They MUST
NOT make outbound network calls — the codegen pipeline is offline once the
spec is produced.