"""Verify the ROS2 node generator renders the expected artifact set
without invoking the LLM (we feed a spec directly).
"""

from robocopilot.generators import ROS2NodeGenerator


def test_render_minimal_subscriber() -> None:
    gen = ROS2NodeGenerator()
    spec = {
        "package_name": "demo_pkg",
        "node_name": "laser_listener",
        "node_kind": "subscriber",
        "topic": "/scan",
        "msg_type": "sensor_msgs/msg/LaserScan",
        "qos_profile": "sensor_data",
        "description": "Logs the closest LaserScan range.",
        "dependencies": ["rclpy", "sensor_msgs"],
    }
    result = gen.render(spec)
    paths = [a["path"] for a in result.artifacts]

    expected = {
        "demo_pkg/package.xml",
        "demo_pkg/setup.py",
        "demo_pkg/setup.cfg",
        "demo_pkg/demo_pkg/__init__.py",
        "demo_pkg/demo_pkg/laser_listener.py",
        "demo_pkg/launch/laser_listener.launch.py",
        "demo_pkg/resource/demo_pkg",
        "demo_pkg/README.md",
    }
    assert expected.issubset(set(paths))
    node_src = next(a for a in result.artifacts if a["path"].endswith("laser_listener.py"))
    assert "rclpy" in node_src["content"]
    assert "/scan" in node_src["content"]
