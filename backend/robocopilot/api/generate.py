"""Generator endpoints — one route per supported template family."""

from __future__ import annotations

import time

from fastapi import APIRouter, HTTPException

from ..generators import (
    IsaacSceneGenerator,
    MoveIt2Generator,
    Nav2BTGenerator,
    ROS2NodeGenerator,
    RoboticsGenerator,
    URDFGenerator,
    XacroGenerator,
)
from ..logging import get_logger
from ..schemas import FileArtifact, GenerateRequest, GenerateResponse

router = APIRouter()
log = get_logger("api.generate")

# Registered generator factory map.
_REGISTRY: dict[str, type[RoboticsGenerator]] = {
    "ros2_node": ROS2NodeGenerator,
    "moveit2": MoveIt2Generator,
    "nav2_bt": Nav2BTGenerator,
    "urdf": URDFGenerator,
    "isaac_scene": IsaacSceneGenerator,
    "xacro": XacroGenerator,
}


async def _run(kind: str, req: GenerateRequest) -> GenerateResponse:
    cls = _REGISTRY.get(kind)
    if cls is None:
        raise HTTPException(status_code=404, detail=f"Unknown generator: {kind}")
    gen = cls()
    log.info("Generator '{}' invoked. prompt={!r}", kind, req.prompt[:120])
    t0 = time.perf_counter()
    try:
        result = await gen.run(req.prompt, dict(req.options))
    except Exception as exc:  # pragma: no cover — surfaced via HTTP
        log.exception("Generator '{}' failed: {}", kind, exc)
        raise HTTPException(status_code=422, detail=f"Generator failed: {exc}") from exc
    elapsed_ms = (time.perf_counter() - t0) * 1000

    return GenerateResponse(
        artifacts=[FileArtifact(**a) for a in result.artifacts],
        summary=result.summary,
        notes=result.notes,
        elapsed_ms=elapsed_ms,
    )


@router.post("/ros2_node", response_model=GenerateResponse)
async def gen_ros2_node(req: GenerateRequest) -> GenerateResponse:
    return await _run("ros2_node", req)


@router.post("/moveit2", response_model=GenerateResponse)
async def gen_moveit2(req: GenerateRequest) -> GenerateResponse:
    return await _run("moveit2", req)


@router.post("/nav2_bt", response_model=GenerateResponse)
async def gen_nav2_bt(req: GenerateRequest) -> GenerateResponse:
    return await _run("nav2_bt", req)


@router.post("/urdf", response_model=GenerateResponse)
async def gen_urdf(req: GenerateRequest) -> GenerateResponse:
    return await _run("urdf", req)


@router.post("/isaac_scene", response_model=GenerateResponse)
async def gen_isaac_scene(req: GenerateRequest) -> GenerateResponse:
    return await _run("isaac_scene", req)


@router.post("/xacro", response_model=GenerateResponse)
async def gen_xacro(req: GenerateRequest) -> GenerateResponse:
    return await _run("xacro", req)


@router.get("/_registry")
async def registry() -> dict[str, list[str]]:
    """Introspection endpoint: list available generators."""
    return {"generators": sorted(_REGISTRY.keys())}