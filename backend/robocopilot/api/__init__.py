"""HTTP API routes (versioned under ``/api/v1``)."""

from fastapi import APIRouter

from .chat import router as chat_router
from .colcon import router as colcon_router
from .explain import router as explain_router
from .generate import router as generate_router
from .health import router as health_router
from .memory import router as memory_router
from .sim import router as sim_router
from .workspace import router as workspace_router

api_router = APIRouter()
api_router.include_router(health_router, tags=["health"])
api_router.include_router(chat_router, prefix="/chat", tags=["chat"])
api_router.include_router(generate_router, prefix="/generate", tags=["generate"])
api_router.include_router(explain_router, prefix="/explain", tags=["explain"])
api_router.include_router(workspace_router, prefix="/workspace", tags=["workspace"])
api_router.include_router(sim_router, prefix="/sim", tags=["sim"])
api_router.include_router(colcon_router, prefix="/colcon", tags=["colcon"])
api_router.include_router(memory_router, prefix="/memory", tags=["memory"])

__all__ = ["api_router"]
