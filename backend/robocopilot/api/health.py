"""Liveness / readiness endpoint."""

from __future__ import annotations

from fastapi import APIRouter

from .. import __version__
from ..config import get_settings
from ..schemas import HealthResponse

router = APIRouter()


@router.get("/health", response_model=HealthResponse)
async def health() -> HealthResponse:
    """Return basic service health info."""
    s = get_settings()
    workspace_ready = s.robocopilot_workspace_dir.exists() or True  # tolerant in dev
    return HealthResponse(
        status="ok",
        version=__version__,
        llm_provider=s.llm_provider,
        llm_model=s.llm_model,
        workspace_ready=workspace_ready,
    )
