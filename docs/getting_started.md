# Getting Started

This guide walks you from clone-to-first-generation in under 5 minutes.

## Requirements

- **Python ≥ 3.10**
- **Node ≥ 20** (frontend) — *only needed if you want the UI*
- **Docker ≥ 24** (optional but recommended)
- An **OpenAI-compatible API key** (OpenAI, Azure, Ollama, vLLM, DeepSeek, Qwen, Together)

## 1. Clone and configure

```bash
git clone https://github.com/robocopilot/robocopilot-x.git
cd robocopilot-x
cp .env.example .env
# Edit .env:
#   - LLM_API_KEY       — your provider key
#   - LLM_API_BASE      — defaults to OpenAI
#   - LLM_MODEL         — e.g. "gpt-4o-mini" or "qwen2.5-coder:7b"
```

### Using a local model (Ollama)

```bash
ollama pull qwen2.5-coder:7b
# .env:
LLM_PROVIDER=ollama
LLM_API_BASE=http://localhost:11434/v1
LLM_API_KEY=ollama        # any non-empty placeholder
LLM_MODEL=qwen2.5-coder:7b
```

## 2. Run with Docker (recommended)

```bash
docker compose up --build
```

Open:

- UI:  http://localhost:3000
- API: http://localhost:8000/docs

## 3. Or run locally

```bash
# Terminal A — backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
uvicorn robocopilot.main:app --reload --port 8000

# Terminal B — frontend
cd ../frontend
pnpm install
pnpm dev
```

## 4. Your first generation

cURL:

```bash
curl -s -X POST http://localhost:8000/api/v1/generate/ros2_node \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Create a ROS2 subscriber for sensor_msgs/LaserScan that logs the closest range."}' | jq
```

You should see an `artifacts` array containing `package.xml`, `setup.py`, `<pkg>/<node>.py`,
and a `launch/*.launch.py`.

UI: head to **Workspace → ROS2 Node** and submit the same prompt. Click any
file in the tree to preview it in the Monaco editor.

## 5. Persisting artifacts

Generated files exist only in the response by default. To write them to the
workspace mount (`/workspace` inside the container, configurable via
`ROBOCOPILOT_WORKSPACE_DIR`):

```bash
curl -X POST http://localhost:8000/api/v1/workspace/write \
  -H "Content-Type: application/json" \
  -d @<(jq -n --slurpfile r <(curl -s ...) '{files: $r[0].artifacts, subdir: "my_pkg"}')
```

Or download a zip:

```bash
curl -O -J 'http://localhost:8000/api/v1/workspace/zip?subdir=my_pkg'
```

## Next steps

- [Architecture deep-dive](architecture.md)
- [Agent loop reference](agents.md)
- [ROS2 generator reference](ros2.md)
- [Isaac Sim generator reference](isaacsim.md)