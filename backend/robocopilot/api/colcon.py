"""colcon build endpoint — build and auto-repair ROS2 packages."""

from __future__ import annotations

import asyncio
import re
import time

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from ..config import get_settings
from ..logging import get_logger

router = APIRouter()
log = get_logger("api.colcon")


class ColconBuildRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    package_name: str = Field(..., min_length=1)
    workspace_subdir: str | None = None
    timeout_s: int = Field(default=120, ge=10, le=600)


class ColconBuildResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ok: bool
    summary: str = ""
    errors: list[dict] = []
    repair_hints: list[str] = []
    duration_s: float = 0.0


@router.post("/build", response_model=ColconBuildResponse)
async def colcon_build(req: ColconBuildRequest) -> ColconBuildResponse:
    """Run colcon build on a generated ROS2 package with auto-repair hints on failure."""
    settings = get_settings()
    ws_dir = settings.robocopilot_workspace_dir
    if req.workspace_subdir:
        ws_dir = ws_dir / req.workspace_subdir

    if not ws_dir.exists():
        raise HTTPException(status_code=404, detail=f"Workspace not found: {ws_dir}")

    t0 = time.perf_counter()
    try:
        proc = await asyncio.create_subprocess_exec(
            "colcon",
            "build",
            "--packages-select",
            req.package_name,
            stdout=asyncio.subprocess.PIPE,
            stderr=asyncio.subprocess.PIPE,
            cwd=str(ws_dir),
        )
        _stdout, stderr = await asyncio.wait_for(
            proc.communicate(),
            timeout=req.timeout_s,
        )
    except asyncio.TimeoutError:
        raise HTTPException(
            status_code=408, detail=f"Build timed out after {req.timeout_s}s"
        ) from None
    except FileNotFoundError:
        raise HTTPException(status_code=501, detail="colcon not found on PATH") from None

    duration_s = time.perf_counter() - t0
    ok = proc.returncode == 0

    if ok:
        return ColconBuildResponse(
            ok=True,
            summary=f"colcon build succeeded for {req.package_name} in {duration_s:.1f}s",
            duration_s=duration_s,
        )

    # Parse errors and provide hints
    stderr_str = stderr.decode(errors="replace")
    errors = []
    for m in re.finditer(r"(\S+\.py):(\d+):\s*(.+)", stderr_str):
        errors.append({"file": m.group(1), "line": int(m.group(2)), "message": m.group(3)})
    if not errors:
        for line in stderr_str.splitlines()[:5]:
            if line.strip():
                errors.append({"message": line.strip()})

    return ColconBuildResponse(
        ok=False,
        summary=f"colcon build failed for {req.package_name}",
        errors=errors[:10],
        repair_hints=_generate_hints(errors),
        duration_s=duration_s,
    )


def _generate_hints(errors: list[dict]) -> list[str]:
    hints = []
    for err in errors[:5]:
        msg = err.get("message", "").lower()
        if "modulenotfound" in msg or "importerror" in msg:
            hints.append("Missing dependency — add to package.xml and setup.py")
        elif "syntaxerror" in msg:
            hints.append("Syntax error — check Jinja2 template rendering")
        elif "indentationerror" in msg:
            hints.append("Indentation error — likely Jinja2 whitespace issue")
    return hints or ["Review build errors and fix the generated source files"]
