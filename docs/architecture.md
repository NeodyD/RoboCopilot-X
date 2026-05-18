# Architecture

A high-level tour of the RoboCopilot-X system.

## Top-level component diagram

```
┌───────────────────────────────────────────────────────────────────────────────┐
│                                   Browser                                     │
│  ┌─────────────────┐    ┌──────────────────┐    ┌──────────────────────────┐  │
│  │ Sidebar (chooser)│   │ File tree (Mock  │   │  Chat + Code preview     │  │
│  │                 │    │  / artifacts)    │   │  (Monaco, streaming SSE) │  │
│  └────────┬────────┘    └─────────┬────────┘   └──────────────┬───────────┘  │
└───────────┼─────────────────────────┼───────────────────────────┼─────────────┘
            │           HTTP / SSE     │                           │
            ▼                          ▼                           ▼
┌───────────────────────────────────────────────────────────────────────────────┐
│                              FastAPI Backend                                  │
│  /api/v1/chat          /api/v1/generate/*       /api/v1/explain                │
│  /api/v1/workspace/*   /api/v1/health                                          │
│                                                                                │
│   ┌──────────────────────────────────────────────────────────────────────┐    │
│   │              Provider-agnostic LLMClient (httpx + tenacity)          │    │
│   └──────────────────────────────────────────────────────────────────────┘    │
└─────────────────────────┬──────────────────────────────────────────┬──────────┘
                          │                                          │
                          ▼                                          ▼
                ┌──────────────────────┐                ┌──────────────────────┐
                │     Generators       │                │   Agent loop         │
                │  (Jinja2 templates)  │                │   (LangGraph)        │
                │  ros2_node, urdf…    │                │  planner → executor  │
                │                      │                │  → critic → validator │
                └──────────┬───────────┘                └────────────┬─────────┘
                           │                                         │
                           ▼                                         ▼
                ros_templates/, isaac_templates/             agents/tools/REGISTRY
```

## Key design choices

### 1. Two-phase codegen

We split the LLM and the renderer:

1. **LLM extracts a JSON spec** from natural language.
2. **Jinja2 templates render the artifacts** from that spec.

This dramatically reduces hallucination on framework-specific syntax
(URDF inertia tensors, MoveIt PlannerInterface arguments, Nav2 BT XML).

### 2. Provider abstraction

The backend speaks the OpenAI `/v1/chat/completions` wire format. Any
compatible provider works:

| Provider | `LLM_API_BASE`                         |
|----------|----------------------------------------|
| OpenAI   | `https://api.openai.com/v1`            |
| Azure    | `https://<resource>.openai.azure.com/openai/deployments/<dep>` |
| Ollama   | `http://localhost:11434/v1`            |
| vLLM     | `http://localhost:8000/v1`             |
| DeepSeek | `https://api.deepseek.com/v1`          |
| Qwen     | `https://dashscope.aliyuncs.com/compatible-mode/v1` |

### 3. Streaming-first

All chat is streamed via SSE (`sse-starlette`). The frontend uses the native
`fetch` + `ReadableStream` API so we avoid the legacy `EventSource` global
that doesn't support custom headers.

### 4. Workspace is a simple mount

We deliberately *don't* implement multi-tenant isolation in v0.1. A single
mount (`ROBOCOPILOT_WORKSPACE_DIR`) accepts artifact writes and serves zips.
Adding user-scoped subdirectories is straightforward — see `api/workspace.py`.

### 5. Agent loop is small

The LangGraph is 4 nodes: **planner → executor → critic → validator**. It
loops at most `ROBOCOPILOT_AGENT_MAX_STEPS` times. Every tool call result is
captured in the agent state for replay and debugging.

## Security model

- **Path traversal**: `api/workspace.py::_resolve` re-canonicalises paths and
  rejects any that escape the workspace root.
- **Prompt injection**: We treat *all* generator inputs as untrusted. The
  Jinja2 environment uses `StrictUndefined` and disables HTML autoescape only
  for known-safe template kinds (.py, .xml, .yaml, ...).
- **Outbound calls**: Only the LLM client makes outbound HTTP. Templates are
  pure-Python; no eval, no exec.
- **Secrets**: API keys live in env vars only. `Settings.llm_api_key` has
  `repr=False`.

## Extending

| You want to…                          | Change…                                  |
|---------------------------------------|------------------------------------------|
| Add a new generator                   | `backend/robocopilot/generators/*.py`, a `prompts/*.system.md`, and a `ros_templates/<name>/` |
| Add a new agent tool                  | `agents/tools/*.py`, register in `agents/tools/__init__.py` |
| Swap the LLM provider                 | Edit `.env` (`LLM_*`)                    |
| Change UI theme                       | `frontend/tailwind.config.ts`            |
| Add a CI lint step                    | `.github/workflows/ci.yml`               |

## Data flow example: "Create a LaserScan subscriber"

```
1. User submits prompt in the UI
2. Frontend POSTs /api/v1/generate/ros2_node
3. ROS2NodeGenerator.extract_spec() calls LLMClient.complete()
   → LLM returns {"package_name": "...", "msg_type": "sensor_msgs/msg/LaserScan", ...}
4. ROS2NodeGenerator.render(spec) renders 8 Jinja2 templates
5. Backend returns GenerateResponse(artifacts=[...])
6. Frontend updates FileTree + Monaco preview
```