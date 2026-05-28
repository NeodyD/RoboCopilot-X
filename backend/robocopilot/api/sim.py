"""Simulation validation endpoints — smoke-test generated code in sim backends."""

from __future__ import annotations

from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from ..logging import get_logger
from ..sim.runner import SimValidationRunner, ValidationResult

router = APIRouter()
log = get_logger("api.sim")


class SmokeTestRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    package_path: str = Field(
        ..., min_length=1, description="Relative path under workspace to the ROS2 package"
    )
    backend: str = Field(
        default="none", description="Simulation backend: 'gazebo', 'isaac', or 'none'"
    )
    timeout_s: int = Field(default=60, ge=10, le=300, description="Timeout in seconds")


class SmokeTestResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    ok: bool
    backend: str
    status: str
    stdout: str = ""
    stderr: str = ""
    duration_s: float = 0.0
    details: dict = {}


@router.post("/smoke_test", response_model=SmokeTestResponse)
async def smoke_test(req: SmokeTestRequest) -> SmokeTestResponse:
    """Run a simulation smoke test on a generated ROS2 package."""
    runner = SimValidationRunner()

    if req.backend not in ("gazebo", "isaac", "none"):
        raise HTTPException(status_code=400, detail=f"Unknown backend: {req.backend}")

    result: ValidationResult
    if req.backend == "isaac":
        result = await runner.validate_isaac_scene(
            req.package_path,
            timeout_s=req.timeout_s,
        )
    else:
        result = await runner.validate_ros2_node(
            req.package_path,
            backend=req.backend,
            timeout_s=req.timeout_s,
        )

    log.info(f"Smoke test: backend={result.backend} path={req.package_path} status={result.status}")

    return SmokeTestResponse(
        ok=result.ok,
        backend=result.backend,
        status=result.status,
        stdout=result.stdout[:5000],
        stderr=result.stderr[:5000],
        duration_s=result.duration_s,
        details=result.details,
    )
