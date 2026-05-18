"""Logging setup.

We use loguru as the application logger and intercept standard ``logging``
records so that FastAPI / uvicorn / httpx logs are routed through the same
sink with structured formatting.
"""

from __future__ import annotations

import logging
import sys
from typing import Any

from loguru import logger

from .config import get_settings


class _InterceptHandler(logging.Handler):
    """Forward stdlib log records to loguru."""

    def emit(self, record: logging.LogRecord) -> None:  # noqa: D401
        try:
            level: str | int = logger.level(record.levelname).name
        except ValueError:
            level = record.levelno
        frame, depth = logging.currentframe(), 2
        while frame.f_code.co_filename == logging.__file__ and frame.f_back:
            frame = frame.f_back
            depth += 1
        logger.opt(depth=depth, exception=record.exc_info).log(level, record.getMessage())


def configure_logging() -> None:
    """Initialise the loguru sink and intercept stdlib logging."""
    settings = get_settings()
    logger.remove()
    logger.add(
        sys.stdout,
        level=settings.robocopilot_log_level,
        backtrace=False,
        diagnose=False,
        enqueue=False,
        format=(
            "<green>{time:YYYY-MM-DD HH:mm:ss.SSS}</green> "
            "<level>{level: <8}</level> "
            "<cyan>{name}</cyan>:<cyan>{function}</cyan>:<cyan>{line}</cyan> - "
            "<level>{message}</level>"
        ),
    )
    logging.basicConfig(handlers=[_InterceptHandler()], level=0, force=True)
    for noisy in ("uvicorn", "uvicorn.access", "uvicorn.error", "httpx"):
        logging.getLogger(noisy).handlers = [_InterceptHandler()]
        logging.getLogger(noisy).propagate = False


def get_logger(name: str | None = None) -> Any:
    """Return a bound loguru logger."""
    return logger.bind(component=name or "robocopilot")