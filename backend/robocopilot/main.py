"""FastAPI application factory and ASGI entrypoint.

Run locally:

    uvicorn robocopilot.main:app --reload --port 8000

The app exposes versioned routes under ``/api/v1/*``. See ``robocopilot.api``
for the route registry.
"""

from __future__ import annotations

import time
from contextlib import asynccontextmanager
from typing import AsyncIterator

from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse

from . import __version__
from .api import api_router
from .config import get_settings
from .logging import configure_logging, get_logger

log = get_logger("main")


@asynccontextmanager
async def _lifespan(_app: FastAPI) -> AsyncIterator[None]:
    """Application lifespan: configure logging and warm caches."""
    configure_logging()
    settings = get_settings()
    log.info(
        "RoboCopilot-X v{} starting | provider={} model={}",
        __version__,
        settings.llm_provider,
        settings.llm_model,
    )
    yield
    log.info("RoboCopilot-X shutting down")


def create_app() -> FastAPI:
    """FastAPI app factory (preferred for tests / multi-worker setups)."""
    settings = get_settings()

    app = FastAPI(
        title="RoboCopilot-X",
        version=__version__,
        description=(
            "LLM-powered robotics development copilot for ROS2 and embodied AI workflows. "
            "Generates ROS2 nodes, MoveIt2 tasks, Nav2 behavior trees, URDF, and Isaac Sim "
            "templates from natural language."
        ),
        docs_url="/docs",
        redoc_url="/redoc",
        openapi_url="/openapi.json",
        lifespan=_lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.cors_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.middleware("http")
    async def _timing_middleware(request: Request, call_next):  # type: ignore[no-untyped-def]
        start = time.perf_counter()
        response = await call_next(request)
        response.headers["x-process-ms"] = f"{(time.perf_counter() - start) * 1000:.2f}"
        return response

    @app.exception_handler(Exception)
    async def _global_exception_handler(_req: Request, exc: Exception) -> JSONResponse:
        log.exception("Unhandled exception: {}", exc)
        return JSONResponse(status_code=500, content={"detail": "Internal server error"})

    app.include_router(api_router, prefix="/api/v1")
    return app


app = create_app()