"""Pydantic v2 schemas exposed by the public API.

These are deliberately concise and use ``model_config = ConfigDict(extra="forbid")``
so unknown fields are rejected — important for an LLM-facing surface where the
client may hallucinate keys.
"""

from __future__ import annotations

from typing import Literal

from pydantic import BaseModel, ConfigDict, Field

# ---------------------------------------------------------------------------
# Generic chat
# ---------------------------------------------------------------------------


class ChatMessage(BaseModel):
    model_config = ConfigDict(extra="forbid")
    role: Literal["user", "assistant", "system", "tool"]
    content: str = Field(..., min_length=1)


class ChatRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    messages: list[ChatMessage] = Field(..., min_length=1)
    model: str | None = None
    temperature: float | None = Field(default=None, ge=0.0, le=2.0)
    stream: bool = True


# ---------------------------------------------------------------------------
# Generators
# ---------------------------------------------------------------------------


class GenerateRequest(BaseModel):
    """Request envelope for all ``/generate/*`` endpoints."""

    model_config = ConfigDict(extra="forbid")
    prompt: str = Field(..., min_length=4)
    model: str | None = None
    temperature: float | None = Field(default=None, ge=0.0, le=2.0)
    # Free-form metadata. Each generator inspects keys it cares about.
    options: dict[str, str | int | float | bool] = Field(default_factory=dict)


class FileArtifact(BaseModel):
    model_config = ConfigDict(extra="forbid")
    path: str
    language: str = "plaintext"
    content: str


class GenerateResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    artifacts: list[FileArtifact]
    summary: str
    notes: list[str] = Field(default_factory=list)
    elapsed_ms: float = 0.0


# ---------------------------------------------------------------------------
# Explain
# ---------------------------------------------------------------------------


class ExplainRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")
    code: str = Field(..., min_length=1)
    filename: str | None = None
    language: str | None = None
    focus: Literal["architecture", "bug-hunt", "ros-topology", "performance"] = "architecture"


class ExplainResponse(BaseModel):
    model_config = ConfigDict(extra="forbid")
    explanation: str
    bullets: list[str] = Field(default_factory=list)


# ---------------------------------------------------------------------------
# Health
# ---------------------------------------------------------------------------


class HealthResponse(BaseModel):
    status: Literal["ok", "degraded"] = "ok"
    version: str
    llm_provider: str
    llm_model: str
    workspace_ready: bool
