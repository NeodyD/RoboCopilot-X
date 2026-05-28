"""Streaming chat endpoint.

We expose a *server-sent events* (SSE) stream so the Next.js frontend can
render tokens as they arrive. Each event is a JSON object:

    {"type": "delta", "content": "..."}
    {"type": "done"}
    {"type": "error", "message": "..."}
"""

from __future__ import annotations

import json
from collections.abc import AsyncIterator

from fastapi import APIRouter, HTTPException
from sse_starlette.sse import EventSourceResponse

from ..llm import get_llm_client
from ..llm.client import LLMError
from ..logging import get_logger
from ..schemas import ChatRequest

router = APIRouter()
log = get_logger("api.chat")

_ROBOTICS_SYSTEM = (
    "You are RoboCopilot-X, an expert robotics engineering assistant fluent in ROS2 "
    "(Humble/Iron), MoveIt2, Nav2, URDF/Xacro, Isaac Sim, and embodied AI. "
    "Always prefer concrete, runnable code. Cite QoS, lifecycle, and topic types where "
    "relevant. When unsure, ask one focused clarifying question instead of guessing."
)


@router.post("")
async def chat(req: ChatRequest) -> EventSourceResponse:
    """Stream a chat completion as SSE."""
    llm = get_llm_client()

    # Prepend the robotics system prompt unless the caller already supplied one.
    messages = [m.model_dump() for m in req.messages]
    if not messages or messages[0]["role"] != "system":
        messages = [{"role": "system", "content": _ROBOTICS_SYSTEM}, *messages]

    async def _stream() -> AsyncIterator[dict[str, str]]:
        try:
            async for delta in llm.stream(
                messages,
                model=req.model,
                temperature=req.temperature,
            ):
                yield {"event": "message", "data": json.dumps({"type": "delta", "content": delta})}
            yield {"event": "message", "data": json.dumps({"type": "done"})}
        except LLMError as exc:
            log.error(f"LLM error during chat: {exc}")
            yield {"event": "message", "data": json.dumps({"type": "error", "message": str(exc)})}

    return EventSourceResponse(_stream(), media_type="text/event-stream")


@router.post("/once")
async def chat_once(req: ChatRequest) -> dict[str, str]:
    """Non-streaming convenience endpoint for tests / cURL."""
    llm = get_llm_client()
    messages = [m.model_dump() for m in req.messages]
    if not messages or messages[0]["role"] != "system":
        messages = [{"role": "system", "content": _ROBOTICS_SYSTEM}, *messages]
    try:
        text = await llm.complete(messages, model=req.model, temperature=req.temperature)
    except LLMError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return {"content": text}
