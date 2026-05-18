# Isaac Sim Generator

The `isaac_scene` generator produces a Python scene script and a `run.sh`
wrapper targeting **NVIDIA Isaac Sim 4.x**.

## What you get

```
isaac/<scene_name>/
├── scene.py    # SimulationApp + omni.isaac.core World
└── run.sh      # Uses $ISAAC_SIM_PATH/python.sh
```

The script:

1. Instantiates `SimulationApp` **before** any other `omni.*` import (required).
2. Spawns each robot as an `Articulation` via `add_reference_to_stage`.
3. Adds `DynamicCuboid` props and `Camera` sensors per the spec.
4. Steps the world until `SIM_APP.is_running()` returns false.

## Prerequisites

- Isaac Sim 4.x installed locally:

```bash
# Linux
~/.local/share/ov/pkg/isaac-sim-4.0.0/
```

- Export the install root before running:

```bash
export ISAAC_SIM_PATH=~/.local/share/ov/pkg/isaac-sim-4.0.0
```

## Run

```bash
cd isaac/<scene_name>
chmod +x run.sh
./run.sh
```

For headless mode, set `headless: true` in the spec (or via options).

## Spec quick reference

| Key | Type | Notes |
|-----|------|-------|
| `scene_name` | string | snake_case |
| `headless`   | bool   | true → no GUI |
| `robots[]`   | list   | `{name, usd, position}` |
| `sensors[]`  | list   | `{name, type, position, resolution}` |
| `props[]`    | list   | `{name, type, position, size}` |

USD paths must be valid in your Isaac asset library, e.g.
`/Isaac/Robots/Franka/franka.usd`.

## Roadmap

- v0.2: Isaac Lab RL training scaffold (`omni.isaac.lab`).
- v0.2: Headless smoke-test runner that boots Isaac, steps 100 frames, exits.
- v0.3: USD-to-URDF round-trip.