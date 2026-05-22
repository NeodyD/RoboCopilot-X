# Changelog

All notable changes to RoboCopilot-X are documented in this file.
The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/)
and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [Unreleased]

## [0.2.0] — 2026-05-22

### Added
- **RAG over user workspace**: `WorkspaceIndexer` + `WorkspaceRetriever` modules for
  indexing and searching uploaded ROS2 workspaces. New API endpoints:
  `POST /workspace/index`, `POST /workspace/search`, `GET /workspace/package/{name}`.
  New agent tool: `workspace_rag_search`.
- **Sim-in-the-loop validation**: `SimValidationRunner` for Gazebo Fortress and Isaac Sim
  smoke tests. Supports static syntax check as fallback. New API endpoint:
  `POST /sim/smoke_test`. New agent tool: `run_sim_validation`.
- **colcon build auto-repair**: Runs `colcon build` on generated packages, parses errors,
  and provides auto-repair hints. New API endpoint: `POST /colcon/build`.
  New agent tool: `run_colcon_build`.
- **First-class Xacro support**: `XacroGenerator` with full xacro:macro, xacro:property,
  xacro:include, transmissions, and Gazebo plugins. New API endpoint:
  `POST /generate/xacro`. New agent tool: `generate_xacro`.
- **Project-level memory**: `MemoryStore` with session (in-memory) and project (file-backed)
  storage. New API endpoints: `POST /memory/session/set|get`, `GET /memory/session/list`,
  `POST /memory/project/set|get|delete`, `GET /memory/project/list`.
- New config settings: `ROBOCOPILOT_RAG_*`, `ROBOCOPILOT_SIM_*`.

### Changed
- Bumped version to 0.2.0
- Agent tool registry now includes 11 tools (was 7)
- Generate registry now includes `xacro` generator

## [0.1.0] — 2026-04-12

### Added
- Initial public release
- ROS2 node / launch / MoveIt2 / Nav2 / URDF / Isaac generators
- LangGraph planner → executor → critic loop
- Next.js workspace with Monaco editor and streaming chat
- Docker compose stack

[Unreleased]: https://github.com/robocopilot/robocopilot-x/compare/v0.1.0...HEAD
[0.1.0]: https://github.com/robocopilot/robocopilot-x/releases/tag/v0.1.0