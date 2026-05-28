"""Memory endpoints — per-session and per-project context storage."""

from __future__ import annotations

from fastapi import APIRouter
from pydantic import BaseModel, ConfigDict, Field

from ..logging import get_logger
from ..memory.store import MemoryStore

router = APIRouter()
log = get_logger("api.memory")

_store: MemoryStore | None = None


def _get_store() -> MemoryStore:
    global _store  # noqa: PLW0603
    if _store is None:
        _store = MemoryStore()
    return _store


# ---------------------------------------------------------------------------
# Schemas
# ---------------------------------------------------------------------------


class MemorySetRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    key: str = Field(..., min_length=1)
    value: object  # Any JSON-serializable value


class MemoryGetRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    key: str = Field(..., min_length=1)


class MemoryDeleteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    key: str = Field(..., min_length=1)


class MemoryResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    key: str
    value: object = None
    found: bool = True


class MemoryListResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    entries: dict


# ---------------------------------------------------------------------------
# Session memory
# ---------------------------------------------------------------------------


@router.post("/session/set")
async def session_set(req: MemorySetRequest) -> MemoryResponse:
    store = _get_store()
    store.set_session(req.key, req.value)
    return MemoryResponse(key=req.key, value=req.value)


@router.post("/session/get")
async def session_get(req: MemoryGetRequest) -> MemoryResponse:
    store = _get_store()
    val = store.get_session(req.key)
    return MemoryResponse(key=req.key, value=val, found=val is not None)


@router.get("/session/list")
async def session_list() -> MemoryListResponse:
    store = _get_store()
    return MemoryListResponse(entries=store.list_session())


@router.post("/session/clear")
async def session_clear() -> dict[str, str]:
    _get_store().clear_session()
    return {"status": "cleared"}


# ---------------------------------------------------------------------------
# Project memory
# ---------------------------------------------------------------------------


@router.post("/project/set")
async def project_set(req: MemorySetRequest) -> MemoryResponse:
    store = _get_store()
    store.set_project(req.key, req.value)
    return MemoryResponse(key=req.key, value=req.value)


@router.post("/project/get")
async def project_get(req: MemoryGetRequest) -> MemoryResponse:
    store = _get_store()
    val = store.get_project(req.key)
    return MemoryResponse(key=req.key, value=val, found=val is not None)


@router.get("/project/list")
async def project_list() -> MemoryListResponse:
    store = _get_store()
    return MemoryListResponse(entries=store.list_project())


@router.post("/project/delete")
async def project_delete(req: MemoryDeleteRequest) -> MemoryResponse:
    store = _get_store()
    found = store.delete_project(req.key)
    return MemoryResponse(key=req.key, found=found)
