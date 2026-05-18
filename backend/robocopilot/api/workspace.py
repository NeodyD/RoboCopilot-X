"""Workspace management: list, write, and zip generated artifacts.

The workspace is a single mounted directory (``ROBOCOPILOT_WORKSPACE_DIR``).
We deliberately keep this simple — no multi-user isolation in v0.1.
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

router = APIRouter()
log = get_logger("api.workspace")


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
    log.info("Workspace wrote {} files (subdir={})", written, req.subdir)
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