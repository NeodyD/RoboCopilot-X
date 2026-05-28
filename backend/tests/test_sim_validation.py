"""Test sim-in-the-loop validation runner (static check mode)."""

from pathlib import Path

import pytest

from robocopilot.sim.runner import SimValidationRunner


@pytest.fixture
def workspace_with_pkg(tmp_path: Path) -> Path:
    """Create a workspace with a simple valid Python package."""
    pkg_dir = tmp_path / "test_pkg"
    pkg_dir.mkdir()
    (pkg_dir / "test_pkg").mkdir()
    (pkg_dir / "test_pkg" / "__init__.py").write_text("")
    (pkg_dir / "test_pkg" / "node.py").write_text(
        "import rclpy\nfrom rclpy.node import Node\n\nclass MyNode(Node):\n    pass\n"
    )
    return tmp_path


@pytest.fixture
def workspace_with_syntax_error(tmp_path: Path) -> Path:
    """Create a workspace with a Python syntax error."""
    pkg_dir = tmp_path / "bad_pkg"
    pkg_dir.mkdir()
    (pkg_dir / "bad_pkg").mkdir()
    (pkg_dir / "bad_pkg" / "__init__.py").write_text("")
    (pkg_dir / "bad_pkg" / "node.py").write_text("def broken(\n")  # syntax error
    return tmp_path


@pytest.mark.asyncio
async def test_static_check_passes(workspace_with_pkg: Path) -> None:
    runner = SimValidationRunner(workspace_dir=workspace_with_pkg)
    result = await runner.validate_ros2_node("test_pkg", backend="none")
    assert result.ok is True
    assert result.status == "passed"
    assert result.backend == "none"


@pytest.mark.asyncio
async def test_static_check_fails_on_syntax_error(workspace_with_syntax_error: Path) -> None:
    runner = SimValidationRunner(workspace_dir=workspace_with_syntax_error)
    result = await runner.validate_ros2_node("bad_pkg", backend="none")
    assert result.ok is False
    assert result.status == "failed"
    assert len(result.details.get("syntax_errors", [])) > 0


@pytest.mark.asyncio
async def test_gazebo_skipped_when_not_available(tmp_path: Path) -> None:
    runner = SimValidationRunner(workspace_dir=tmp_path)
    pkg_dir = tmp_path / "pkg"
    pkg_dir.mkdir()
    (pkg_dir / "pkg").mkdir()
    (pkg_dir / "pkg" / "__init__.py").write_text("")
    result = await runner.validate_ros2_node("pkg", backend="gazebo")
    assert result.status == "skipped"
    assert "gz" in result.details.get("reason", "")
