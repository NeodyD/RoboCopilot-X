"""Test the first-class Xacro generator render (no LLM)."""

from robocopilot.generators import XacroGenerator


def test_render_minimal_xacro() -> None:
    gen = XacroGenerator()
    spec = {
        "robot_name": "test_bot",
        "filename": "test_bot",
        "links": [
            {
                "name": "base_link",
                "geometry": {"type": "box", "size": [0.5, 0.5, 0.3]},
                "mass": 5.0,
            },
        ],
        "joints": [],
        "includes": [],
        "properties": [
            {"name": "wheel_radius", "value": "0.05"},
            {"name": "wheel_length", "value": "0.02"},
        ],
        "macros": [
            {
                "name": "wheel",
                "params": ["prefix"],
                "body": {
                    "links": [
                        {
                            "name": "${prefix}_wheel",
                            "geometry": {
                                "type": "cylinder",
                                "radius_var": "wheel_radius",
                                "length_var": "wheel_length",
                            },
                        },
                    ],
                    "joints": [],
                },
            },
        ],
        "transmissions": [],
        "gazebo_plugins": [],
    }
    result = gen.render(spec)
    assert len(result.artifacts) == 1
    artifact = result.artifacts[0]
    assert artifact["path"] == "description/test_bot.urdf.xacro"
    assert "xacro:property" in artifact["content"]
    assert "wheel_radius" in artifact["content"]
    assert "xacro:macro" in artifact["content"]
    assert "default_inertial" in artifact["content"]


def test_render_xacro_with_transmissions() -> None:
    gen = XacroGenerator()
    spec = {
        "robot_name": "arm_bot",
        "links": [
            {
                "name": "base_link",
                "geometry": {"type": "cylinder", "radius": 0.1, "length": 0.3},
                "mass": 2.0,
            },
            {
                "name": "upper_arm",
                "geometry": {"type": "box", "size": [0.1, 0.1, 0.4]},
                "mass": 1.0,
            },
        ],
        "joints": [
            {
                "name": "shoulder",
                "type": "revolute",
                "parent": "base_link",
                "child": "upper_arm",
                "origin": {"xyz": [0, 0, 0.15], "rpy": [0, 0, 0]},
                "axis": {"xyz": [0, 1, 0]},
                "limit": {"lower": -1.57, "upper": 1.57, "effort": 50, "velocity": 1.0},
            },
        ],
        "includes": [],
        "properties": [],
        "macros": [],
        "transmissions": [
            {"joint": "shoulder", "actuator": "shoulder_motor", "mechanical_reduction": 100},
        ],
        "gazebo_plugins": [],
    }
    result = gen.render(spec)
    content = result.artifacts[0]["content"]
    assert "transmission" in content
    assert "shoulder_motor" in content
