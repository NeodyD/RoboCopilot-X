# Agents

RoboCopilot-X uses a small **LangGraph** loop to coordinate generators,
linters, and workspace writes. The graph is deliberately legible.

## Graph

```
START → planner → executor → critic ─┬→ validator → END
                                     │
                                     └→ planner   (RETRY, bounded by max_iterations)
```

| Node       | Responsibility |
|------------|----------------|
| `planner`  | LLM emits `{ "plan": [{"tool": "...", "args": {...}, "reason": "..."}] }` |
| `executor` | Iterates the plan, dispatching to tools in `REGISTRY` |
| `critic`   | LLM-as-a-judge. Returns `VERDICT=OK` or `VERDICT=RETRY` |
| `validator`| Deterministic post-checks; populates `final_summary` |

State is a `TypedDict` (see [`agents/state.py`](../agents/state.py)). It is
intentionally JSON-serialisable so we can persist runs in v0.2.

## Tools

All tools implement:

```python
@dataclass
class AgentTool:
    name: str
    description: str
    schema: dict          # JSON Schema for arguments
    fn: ToolFn            # async (**kwargs) -> ToolResult
```

Built-in tools:

| Tool                       | Purpose |
|----------------------------|---------|
| `generate_ros2_node`       | Run `ROS2NodeGenerator` |
| `generate_moveit2_task`    | Run `MoveIt2Generator` |
| `generate_nav2_bt`         | Run `Nav2BTGenerator` |
| `generate_urdf`            | Run `URDFGenerator` |
| `generate_isaac_scene`     | Run `IsaacSceneGenerator` |
| `workspace_write`          | Persist files to the workspace mount |
| `ros2_lint`                | Heuristic Python lint for ROS2 nodes (v0.1 stub) |

### Adding a tool

1. Create `agents/tools/my_tool.py`:

```python
from .base import AgentTool, ToolResult

async def _run(**kwargs) -> ToolResult:
    # ... do work ...
    return ToolResult(ok=True, output={"value": 42})

my_tool = AgentTool(
    name="my_tool",
    description="What this tool does.",
    schema={"type": "object", "properties": {"x": {"type": "number"}}},
    fn=_run,
)
```

2. Register in [`agents/tools/__init__.py`](../agents/tools/__init__.py):

```python
from .my_tool import my_tool
REGISTRY["my_tool"] = my_tool
```

3. (Optional) extend the planner system prompt so the LLM knows when to use it.

## Running the graph programmatically

```python
import asyncio
from agents import build_graph

graph = build_graph(max_iterations=3)

async def main():
    state = await graph.ainvoke({
        "user_request": "Subscriber for /scan that logs closest range, then persist.",
        "max_iterations": 3,
    })
    print(state["final_summary"])

asyncio.run(main())
```

## Future work

- Streaming partial agent state to the UI (v0.2).
- Persistent run replay with structured event log (v0.2).
- LangGraph checkpoints + human-in-the-loop pauses (v0.3).