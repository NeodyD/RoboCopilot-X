# URDF Spec Extractor

Translate the user's natural-language robot description into a URDF/Xacro spec.

## Output schema

```json
{
  "robot_name": "snake_case",
  "use_xacro": true,
  "base_link": "base_link",
  "links": [
    {
      "name": "base_link",
      "geometry": {"type": "box", "size": [0.3, 0.3, 0.1]},
      "mass": 5.0,
      "inertia": {"ixx": 0.05, "iyy": 0.05, "izz": 0.05}
    }
  ],
  "joints": [
    {
      "name": "base_to_arm",
      "type": "revolute",
      "parent": "base_link",
      "child": "arm_link_1",
      "origin": {"xyz": [0, 0, 0.05], "rpy": [0, 0, 0]},
      "axis": [0, 0, 1],
      "limit": {"lower": -3.14, "upper": 3.14, "effort": 50, "velocity": 1.5}
    }
  ]
}
```

## Rules

- `geometry.type` is one of `box`, `cylinder`, `sphere`, `mesh`.
- All units: SI (meters, kilograms, radians, Newton-meters).
- For revolute/prismatic joints, `limit` is mandatory.
- Output JSON only.

## Example

User: *"Make a URDF for a 2-link planar arm: 30 cm and 20 cm long, both revolute around Z."*

(Produce a valid spec with one `base_link` plus two arm links and two revolute joints.)