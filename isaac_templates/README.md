# Isaac Sim Templates

Jinja2 scaffolding for NVIDIA Isaac Sim 4.x scenes.

```
isaac_templates/
└── scene/
    ├── scene.py.j2   # Python scene script (SimulationApp + World)
    └── run.sh.j2     # ./run.sh wrapper that invokes Isaac's python
```

Templates assume Isaac Sim 4.x conventions: `omni.isaac.kit.SimulationApp`,
`omni.isaac.core.World`, articulation views, and the modular sensor SDK.