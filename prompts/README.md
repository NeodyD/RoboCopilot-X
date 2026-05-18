# RoboCopilot-X Prompts

System prompts that drive each generator's *spec-extraction* phase.

Each prompt:

1. Explains the role to the LLM.
2. Provides the **strict JSON schema** the model must return.
3. Includes 2-3 worked examples.

These are stored as `.system.md` files so they can be edited by domain experts
without touching Python. Update the prompt → re-run unit tests → ship.

## Files

- `ros2_node.system.md` — for `ROS2NodeGenerator`
- `moveit2_task.system.md` — for `MoveIt2Generator`
- `nav2_bt.system.md` — for `Nav2BTGenerator`
- `urdf.system.md` — for `URDFGenerator`
- `isaac_scene.system.md` — for `IsaacSceneGenerator`
- `chat.system.md` — global chat system prompt
- `explain.system.md` — code-explainer system prompt