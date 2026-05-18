# RoboCopilot-X Agents

This package implements the **LangGraph-based agent loop** that powers the
RoboCopilot-X workspace. The graph is intentionally small and inspectable:

```
       ┌────────┐      ┌──────────┐      ┌────────┐      ┌─────────┐
START ─►│Planner ├────►│ Executor ├────►│ Critic ├────►│Validator├──► END
       └────────┘      └────┬─────┘      └────────┘      └─────────┘
                            │ (tool calls)
                            ▼
                      ┌────────────┐
                      │  Tools     │
                      │ - codegen  │
                      │ - lint     │
                      │ - workspace│
                      └────────────┘
```

## Nodes

| Node | Responsibility |
|------|----------------|
| **Planner**   | Decompose the user intent into atomic steps. |
| **Executor**  | Invoke tools (ROS2 generator, MoveIt2, URDF…) sequentially. |
| **Critic**    | LLM-as-a-judge step that rates output and may request a rerun. |
| **Validator** | Runs deterministic checks (ament_lint, xacro syntax, MoveIt schema). |

## Tools

Tools live under `agents/tools/` and conform to a minimal protocol:

```python
class AgentTool(Protocol):
    name: str
    description: str
    async def run(self, **kwargs) -> ToolResult: ...
```

Currently registered:

- `generate_ros2_node`
- `generate_moveit2_task`
- `generate_nav2_bt`
- `generate_urdf`
- `generate_isaac_scene`
- `workspace_write`
- `ros2_lint`  *(stub — real impl in v0.2)*

## Extending

Add a new tool by:

1. Creating `agents/tools/my_tool.py` exporting an `AgentTool` instance.
2. Registering it in `agents/tools/__init__.py`.
3. Adding any required prompt scaffolding under `prompts/`.

See `agents/tools/ros2_node.py` as a reference.