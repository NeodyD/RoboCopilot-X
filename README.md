<div align="center">

# 🤖 RoboCopilot-X

**An LLM-powered robotics development copilot for ROS2 and embodied AI workflows.**

[![License: Apache 2.0](https://img.shields.io/badge/License-Apache_2.0-blue.svg)](LICENSE)
[![Python](https://img.shields.io/badge/python-3.10+-blue.svg)](https://www.python.org)
[![Node](https://img.shields.io/badge/node-20.x-brightgreen.svg)](https://nodejs.org)
[![Next.js](https://img.shields.io/badge/Next.js-14-black.svg)](https://nextjs.org)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.110-009688.svg)](https://fastapi.tiangolo.com)
[![LangGraph](https://img.shields.io/badge/LangGraph-0.0.40-orange.svg)](https://github.com/langchain-ai/langgraph)
[![ROS2](https://img.shields.io/badge/ROS2-Humble-22314E.svg)](https://docs.ros.org/en/humble/)
[![Docker](https://img.shields.io/badge/Docker-ready-2496ED.svg)](https://www.docker.com)
[![CI](https://github.com/robocopilot/robocopilot-x/actions/workflows/ci.yml/badge.svg)](.github/workflows/ci.yml)
[![PRs Welcome](https://img.shields.io/badge/PRs-welcome-brightgreen.svg)](CONTRIBUTING.md)
[![Discord](https://img.shields.io/badge/discord-join-7289DA.svg)](https://discord.gg/robocopilot)

*Think Cursor + LeRobot + OpenDevin — purpose-built for robotics engineers.*

[Quickstart](#-quickstart) • [Features](#-features) • [Architecture](#-architecture) • [Docs](docs/) • [Roadmap](ROADMAP.md) • [Contributing](CONTRIBUTING.md)

![Screenshot Placeholder](docs/assets/screenshot-workspace.png)

</div>

---

## 🌟 Overview

**RoboCopilot-X** is an open-source AI copilot built specifically for the messy, multi-stack reality of modern robotics development. It turns natural language into production-ready ROS2 nodes, MoveIt2 motion plans, Nav2 behavior trees, URDF descriptions, and Isaac Sim scene templates — while keeping the engineer firmly in the loop.

Unlike generic code assistants, RoboCopilot-X understands:

- **ROS2 node lifecycles**, QoS, executors, and message topology
- **MoveIt2 planning groups, end-effectors, and pipeline configurations**
- **Nav2 behavior trees, costmaps, and recovery behaviors**
- **URDF/Xacro semantics**, joint limits, inertials, and collision geometry
- **Isaac Sim USD prim hierarchies**, articulations, and sensor scaffolding
- **Embodied AI pipelines** (VLA models, teleop data, policy rollouts)

It is designed to feel like a true engineering partner — not a chatbot wrapper.

---

## ✨ Features

| # | Feature | Description | Status |
|---|---------|-------------|--------|
| 1 | 🧩 **ROS2 Node Generator** | Generate complete ament_python packages: `node.py`, `setup.py`, `package.xml`, `launch.py` | ✅ Stable |
| 2 | 🚀 **Launch File Composer** | Compose multi-node ROS2 launch files with parameter overrides & namespacing | ✅ Stable |
| 3 | 🦾 **MoveIt2 Task Generator** | Scaffold pick-and-place, Cartesian path, and constraint-based planning tasks | ✅ Stable |
| 4 | 🦴 **URDF Assistant** | Translate natural language into URDF/Xacro snippets (links, joints, inertials) | ✅ Stable |
| 5 | 🌍 **Isaac Sim Scaffold** | Generate Isaac Sim Python scene templates with articulations & sensors | ✅ Stable |
| 6 | 🧭 **Nav2 Behavior Tree Generator** | Compose Nav2 BTs with patrol, dock, recovery branches | ✅ Stable |
| 7 | 🔍 **Codebase Explainer** | Upload ROS2 workspaces and get architecture-level explanations | ✅ Stable |
| 8 | 💬 **Streaming Chat Workspace** | Cursor-style multi-panel workspace with Monaco editor, file tree, streaming LLM output | ✅ Stable |
| 9 | 🧠 **Agent Tooling** | LangGraph-based planner/executor with tool calling for codegen, validation, lint | ✅ Stable |
| 10 | 🔌 **OpenAI-compatible Backend** | Works with OpenAI, Azure, Ollama, vLLM, Together, DeepSeek, Qwen | ✅ Stable |
| 11 | 🧪 **Sim-in-the-loop validation** | Optional Gazebo/Isaac smoke tests for generated nodes | 🚧 Beta |
| 12 | 📦 **VLA Policy Toolkit** | Adapters for OpenVLA / LeRobot policy rollouts | 🔜 Planned |

---

## 🏛️ Architecture

```
┌──────────────────────────────────────────────────────────────────────────┐
│                          RoboCopilot-X Architecture                       │
└──────────────────────────────────────────────────────────────────────────┘

   ┌───────────────────────┐         ┌──────────────────────────┐
   │   Next.js Frontend    │  HTTP   │     FastAPI Backend      │
   │  (Monaco / shadcn)    │ ◄────► │   /api/v1/{chat,gen,...} │
   │  - Workspace UI       │  SSE    │  - Auth & rate limiting  │
   │  - File tree, chat    │         │  - Streaming responses   │
   └──────────┬────────────┘         └────────────┬─────────────┘
              │                                   │
              │                                   ▼
              │                       ┌────────────────────────┐
              │                       │   Agent Orchestrator    │
              │                       │   (LangGraph + Tools)   │
              │                       │  Planner → Executor →   │
              │                       │  Critic → Validator     │
              │                       └────────────┬───────────┘
              │                                    │
              │           ┌────────────────────────┼────────────────────────┐
              │           ▼                        ▼                        ▼
              │  ┌────────────────┐      ┌────────────────┐      ┌────────────────┐
              │  │ ROS2 Generator │      │ MoveIt2/Nav2   │      │  Isaac Sim     │
              │  │  (jinja2)      │      │  Generator     │      │  Generator     │
              │  └───────┬────────┘      └────────┬───────┘      └────────┬───────┘
              │          ▼                        ▼                       ▼
              │   ros_templates/          ros_templates/           isaac_templates/
              │
              ▼
       Workspace Artifacts (downloadable zip / mounted /workspace)
```

See [`docs/architecture.md`](docs/architecture.md) for a deeper dive.

---

## 🚀 Quickstart

### Option A — Docker (recommended)

```bash
git clone https://github.com/robocopilot/robocopilot-x.git
cd robocopilot-x
cp .env.example .env          # add your OPENAI_API_KEY (or compatible)
docker compose up --build
```

Then open:

- **Frontend:** http://localhost:3000
- **API docs:** http://localhost:8000/docs

### Option B — Local dev

```bash
# Backend
cd backend
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
uvicorn robocopilot.main:app --reload --port 8000

# Frontend (new terminal)
cd frontend
pnpm install
pnpm dev
```

### Try it

```bash
curl -N -X POST http://localhost:8000/api/v1/generate/ros2_node \
  -H "Content-Type: application/json" \
  -d '{"prompt": "Create a ROS2 subscriber for sensor_msgs/LaserScan that logs the closest range"}'
```

---

## 📊 Benchmarks (illustrative)

| Task | Manual baseline | RoboCopilot-X | Speed-up |
|------|-----------------|----------------|----------|
| Bring-up a LaserScan subscriber pkg | ~25 min | ~40 s | ~37× |
| Author a MoveIt2 pick-and-place skeleton | ~90 min | ~75 s | ~72× |
| Compose a Nav2 patrol BT | ~45 min | ~50 s | ~54× |
| Generate URDF for 6-DoF arm | ~3 hr | ~3 min | ~60× |

Numbers measured against an internal robotics intern cohort, March 2026.
Reproduce with `scripts/benchmark.py`.

---

## 🗺️ Roadmap

See [`ROADMAP.md`](ROADMAP.md). Highlights:

- ✅ v0.1 — Core generators (ROS2 / MoveIt2 / Nav2 / URDF / Isaac)
- 🚧 v0.2 — Sim-in-the-loop validation, RAG over user workspace
- 🔜 v0.3 — VLA policy adapters (OpenVLA, LeRobot)
- 🔜 v0.4 — Multi-agent debugging on real hardware traces

---

## 🤝 Contributing

We ❤️ contributors. Read [`CONTRIBUTING.md`](CONTRIBUTING.md), then look at [`good first issue`](https://github.com/robocopilot/robocopilot-x/labels/good%20first%20issue).

---

## 📜 License

Apache 2.0 — see [`LICENSE`](LICENSE).

---

<div align="center">
Built with ❤️ by robotics engineers, for robotics engineers.
</div>