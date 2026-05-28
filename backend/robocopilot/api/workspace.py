"""Workspace management: list, write, zip generated artifacts, and RAG search.

The workspace is a single mounted directory (``ROBOCOPILOT_WORKSPACE_DIR``).
We deliberately keep this simple — no multi-user isolation in v0.1.

v0.2 additions:
    - ``POST /index``  — build the RAG index over the workspace
    - ``POST /search`` — search the indexed workspace for context
"""

from __future__ import annotations

import io
import zipfile
from pathlib import Path

from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, ConfigDict, Field

from ..config import get_settings
from ..logging import get_logger
from ..rag.retriever import WorkspaceRetriever

router = APIRouter()
log = get_logger("api.workspace")

# Module-level retriever (lazy-initialized)
_retriever: WorkspaceRetriever | None = None


def _get_retriever() -> WorkspaceRetriever:
    global _retriever  # noqa: PLW0603
    if _retriever is None:
        settings = get_settings()
        _retriever = WorkspaceRetriever(settings.robocopilot_workspace_dir)
    return _retriever


class WorkspaceFile(BaseModel):
    model_config = ConfigDict(extra="forbid")
    path: str
    content: str


class WriteRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    files: list[WorkspaceFile] = Field(..., min_length=1)
    subdir: str | None = None  # optional namespace under the workspace root


def _resolve(path_str: str) -> Path:
    root = get_settings().robocopilot_workspace_dir.resolve()
    root.mkdir(parents=True, exist_ok=True)
    candidate = (root / path_str).resolve()
    if not str(candidate).startswith(str(root)):
        raise HTTPException(status_code=400, detail="Path escapes workspace root")
    return candidate


@router.get("/tree")
async def tree() -> dict[str, list[str]]:
    """Return a flat listing of files under the workspace root."""
    root = get_settings().robocopilot_workspace_dir
    root.mkdir(parents=True, exist_ok=True)
    files = [str(p.relative_to(root)) for p in root.rglob("*") if p.is_file()]
    return {"files": sorted(files)}


@router.get("/file")
async def get_file(path: str) -> dict[str, str]:
    """Read a single file from the workspace."""
    target = _resolve(path)
    if not target.is_file():
        raise HTTPException(status_code=404, detail=f"Not found: {path}")
    return {"path": path, "content": target.read_text(encoding="utf-8", errors="replace")}


@router.post("/write")
async def write_files(req: WriteRequest) -> dict[str, int]:
    """Write or overwrite files under the workspace root."""
    written = 0
    for f in req.files:
        rel = f.path if not req.subdir else f"{req.subdir.rstrip('/')}/{f.path}"
        target = _resolve(rel)
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(f.content, encoding="utf-8")
        written += 1
    log.info(f"Workspace wrote {written} files (subdir={req.subdir})")
    return {"written": written}


@router.get("/zip")
async def zip_workspace(subdir: str | None = None) -> StreamingResponse:
    """Stream a zip archive of (a subdir of) the workspace."""
    root = get_settings().robocopilot_workspace_dir
    base = _resolve(subdir) if subdir else root
    if not base.exists():
        raise HTTPException(status_code=404, detail="subdir does not exist")

    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as zf:
        for p in base.rglob("*"):
            if p.is_file():
                zf.write(p, arcname=str(p.relative_to(base)))
    buf.seek(0)
    filename = f"{(subdir or 'workspace').replace('/', '_')}.zip"
    return StreamingResponse(
        buf,
        media_type="application/zip",
        headers={"Content-Disposition": f'attachment; filename="{filename}"'},
    )


# ---------------------------------------------------------------------------
# RAG endpoints (v0.2)
# ---------------------------------------------------------------------------


class SearchRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str = Field(..., min_length=1)
    top_k: int = Field(default=10, ge=1, le=50)
    search_types: list[str] | None = None


class IndexResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    indexed_at: str
    packages: int
    files: int


class SearchResultItem(BaseModel):
    model_config = ConfigDict(extra="forbid")
    path: str
    language: str
    score: float
    match_type: str
    matched_text: str
    snippet: str = ""
    topics: list[dict[str, str]] = []
    symbols: list[str] = []


class SearchResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    query: str
    results: list[SearchResultItem]
    total_indexed_files: int


@router.post("/index", response_model=IndexResponse)
async def build_index() -> IndexResponse:
    """Build or rebuild the RAG index over the workspace."""
    retriever = _get_retriever()
    idx = retriever.reindex()
    return IndexResponse(
        indexed_at=idx.indexed_at,
        packages=len(idx.packages),
        files=len(idx.files),
    )


@router.post("/search", response_model=SearchResponse)
async def search_workspace(req: SearchRequest) -> SearchResponse:
    """Search the indexed workspace for files matching the query."""
    retriever = _get_retriever()
    idx = retriever.ensure_index()
    results = retriever.search(
        req.query,
        top_k=req.top_k,
        search_types=req.search_types,
    )
    return SearchResponse(
        query=req.query,
        results=[
            SearchResultItem(
                path=r.path,
                language=r.language,
                score=r.score,
                match_type=r.match_type,
                matched_text=r.matched_text,
                snippet=r.snippet,
                topics=r.topics,
                symbols=r.symbols,
            )
            for r in results
        ],
        total_indexed_files=len(idx.files),
    )


@router.get("/package/{package_name}")
async def get_package_context(package_name: str) -> dict:
    """Get full context (files, topics, deps) for a ROS2 package."""
    retriever = _get_retriever()
    return retriever.get_package_context(package_name)
