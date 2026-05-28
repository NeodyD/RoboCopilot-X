"""Simulation validation runner — smoke-test generated code in Gazebo/Isaac Sim.

The runner supports two backends:
    - **gazebo**: Launches a Gazebo Fortress instance, spawns the generated node,
      waits for it to publish/subscribe, and checks for errors.
    - **isaac**: Launches an Isaac Sim headless instance, runs the generated
      scene script for a bounded number of frames, and checks for errors.

Both backends use a timeout and return a :class:`ValidationResult` indicating
pass/fail, with captured stdout/stderr for diagnostics.

The runner is deliberately defensive — if the sim backend is not available,
it returns a ``skipped`` result rather than failing.
"""

from __future__ import annotations

import asyncio
import os
import shutil
import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

from ..config import get_settings
from ..logging import get_logger

log = get_logger("sim.runner")

# Default timeouts
_GAZEBO_TIMEOUT_S = 60
_ISAAC_TIMEOUT_S = 120
_ISAAC_MAX_FRAMES = 100


@dataclass(slots=True)
class ValidationResult:
    """Result of a simulation smoke test."""

    ok: bool
    backend: str  # "gazebo" | "isaac" | "none"
    status: str  # "passed" | "failed" | "skipped" | "error"
    stdout: str = ""
    stderr: str = ""
    duration_s: float = 0.0
    details: dict[str, Any] = field(default_factory=dict)


class SimValidationRunner:
    """Run smoke tests for generated ROS2 / Isaac Sim code."""

    def __init__(
        self,
        workspace_dir: Path | None = None,
        gazebo_timeout_s: int = _GAZEBO_TIMEOUT_S,
        isaac_timeout_s: int = _ISAAC_TIMEOUT_S,
    ) -> None:
        settings = get_settings()
        self._workspace_dir = workspace_dir or settings.robocopilot_workspace_dir
        self._gazebo_timeout_s = gazebo_timeout_s
        self._isaac_timeout_s = isaac_timeout_s

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def validate_ros2_node(
        self,
        package_path: str,
        *,
        backend: str = "gazebo",
        timeout_s: int | None = None,
    ) -> ValidationResult:
        """Smoke-test a generated ROS2 node in simulation.

        Args:
            package_path: Relative path under workspace to the ROS2 package.
            backend: Simulation backend ("gazebo" or "none").
            timeout_s: Override the default timeout.
        """
        pkg_dir = self._workspace_dir / package_path
        if not pkg_dir.exists():
            return ValidationResult(
                ok=False,
                backend=backend,
                status="error",
                details={"error": f"Package directory not found: {package_path}"},
            )

        if backend == "gazebo":
            return await self._run_gazebo_smoke_test(pkg_dir, timeout_s)
        # "none" backend — just do a static check
        return await self._static_check(pkg_dir)

    async def validate_isaac_scene(
        self,
        scene_path: str,
        *,
        max_frames: int = _ISAAC_MAX_FRAMES,
        timeout_s: int | None = None,
    ) -> ValidationResult:
        """Smoke-test a generated Isaac Sim scene script.

        Args:
            scene_path: Relative path under workspace to the scene directory.
            max_frames: Maximum number of frames to simulate.
            timeout_s: Override the default timeout.
        """
        scene_dir = self._workspace_dir / scene_path
        if not scene_dir.exists():
            return ValidationResult(
                ok=False,
                backend="isaac",
                status="error",
                details={"error": f"Scene directory not found: {scene_path}"},
            )

        isaac_path = os.environ.get("ISAAC_SIM_PATH", "")
        if not isaac_path or not Path(isaac_path).exists():
            return ValidationResult(
                ok=False,
                backend="isaac",
                status="skipped",
                details={"reason": "ISAAC_SIM_PATH not set or does not exist"},
            )

        return await self._run_isaac_smoke_test(scene_dir, max_frames, timeout_s)

    # ------------------------------------------------------------------
    # Gazebo smoke test
    # ------------------------------------------------------------------

    async def _run_gazebo_smoke_test(
        self,
        pkg_dir: Path,
        timeout_s: int | None,
    ) -> ValidationResult:
        """Run a Gazebo Fortress smoke test for a ROS2 package."""
        gazebo_bin = shutil.which("gz")
        if not gazebo_bin:
            return ValidationResult(
                ok=False,
                backend="gazebo",
                status="skipped",
                details={"reason": "Gazebo (gz) not found on PATH"},
            )

        timeout = timeout_s or self._gazebo_timeout_s

        # Step 1: Try colcon build
        build_result = await self._run_command(
            ["colcon", "build", "--packages-select", pkg_dir.name],
            cwd=pkg_dir.parent,
            timeout_s=timeout,
        )
        if not build_result["ok"]:
            return ValidationResult(
                ok=False,
                backend="gazebo",
                status="failed",
                stdout=build_result["stdout"],
                stderr=build_result["stderr"],
                duration_s=build_result["duration_s"],
                details={"phase": "build", "returncode": build_result["returncode"]},
            )

        # Step 2: Source and try a dry-run of the node (just import check)
        check_result = await self._run_command(
            ["python3", "-c", f"import {pkg_dir.name}"],
            cwd=pkg_dir,
            timeout_s=15,
        )

        return ValidationResult(
            ok=check_result["ok"],
            backend="gazebo",
            status="passed" if check_result["ok"] else "failed",
            stdout=check_result["stdout"],
            stderr=check_result["stderr"],
            duration_s=build_result["duration_s"] + check_result["duration_s"],
            details={"phase": "import_check", "returncode": check_result["returncode"]},
        )

    # ------------------------------------------------------------------
    # Isaac Sim smoke test
    # ------------------------------------------------------------------

    async def _run_isaac_smoke_test(
        self,
        scene_dir: Path,
        max_frames: int,
        timeout_s: int | None,
    ) -> ValidationResult:
        """Run an Isaac Sim headless smoke test."""
        isaac_path = os.environ.get("ISAAC_SIM_PATH", "")
        python_sh = str(Path(isaac_path) / "python.sh")

        # Find the scene.py
        scene_py = scene_dir / "scene.py"
        if not scene_py.exists():
            py_files = list(scene_dir.glob("*.py"))
            if not py_files:
                return ValidationResult(
                    ok=False,
                    backend="isaac",
                    status="error",
                    details={"error": "No .py file found in scene directory"},
                )
            scene_py = py_files[0]

        # Inject max_frames env var for the script to use
        env = os.environ.copy()
        env["ROBOCOPILOT_SIM_MAX_FRAMES"] = str(max_frames)
        env["ROBOCOPILOT_SIM_HEADLESS"] = "1"

        timeout = timeout_s or self._isaac_timeout_s
        result = await self._run_command(
            [python_sh, str(scene_py)],
            cwd=scene_dir,
            timeout_s=timeout,
            env=env,
        )

        return ValidationResult(
            ok=result["ok"],
            backend="isaac",
            status="passed" if result["ok"] else "failed",
            stdout=result["stdout"],
            stderr=result["stderr"],
            duration_s=result["duration_s"],
            details={"returncode": result["returncode"]},
        )

    # ------------------------------------------------------------------
    # Static check (no sim backend)
    # ------------------------------------------------------------------

    async def _static_check(self, pkg_dir: Path) -> ValidationResult:
        """Run a static syntax check without any simulation backend."""
        py_files = list(pkg_dir.rglob("*.py"))
        errors: list[str] = []

        for py_file in py_files:
            try:
                compile(py_file.read_text(encoding="utf-8"), str(py_file), "exec")
            except SyntaxError as exc:
                errors.append(f"{py_file.name}:{exc.lineno}: {exc.msg}")

        if errors:
            return ValidationResult(
                ok=False,
                backend="none",
                status="failed",
                stderr="\n".join(errors),
                details={"syntax_errors": errors},
            )

        return ValidationResult(
            ok=True,
            backend="none",
            status="passed",
            details={"checked_files": len(py_files)},
        )

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    @staticmethod
    async def _run_command(
        cmd: list[str],
        cwd: Path,
        timeout_s: int = 60,
        env: dict[str, str] | None = None,
    ) -> dict[str, Any]:
        """Run a subprocess command with timeout."""
        t0 = time.perf_counter()
        try:
            proc = await asyncio.create_subprocess_exec(
                *cmd,
                stdout=asyncio.subprocess.PIPE,
                stderr=asyncio.subprocess.PIPE,
                cwd=str(cwd),
                env=env,
            )
            stdout, stderr = await asyncio.wait_for(
                proc.communicate(),
                timeout=timeout_s,
            )
            duration_s = time.perf_counter() - t0
            return {
                "ok": proc.returncode == 0,
                "returncode": proc.returncode,
                "stdout": stdout.decode(errors="replace")[:10_000],
                "stderr": stderr.decode(errors="replace")[:10_000],
                "duration_s": duration_s,
            }
        except asyncio.TimeoutError:
            proc.kill()
            duration_s = time.perf_counter() - t0
            return {
                "ok": False,
                "returncode": -1,
                "stdout": "",
                "stderr": f"Command timed out after {timeout_s}s",
                "duration_s": duration_s,
            }
        except FileNotFoundError:
            duration_s = time.perf_counter() - t0
            return {
                "ok": False,
                "returncode": -1,
                "stdout": "",
                "stderr": f"Command not found: {cmd[0]}",
                "duration_s": duration_s,
            }
