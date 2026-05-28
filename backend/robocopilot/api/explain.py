"""Robotics codebase explainer.

Takes a code blob, runs it through a focused system prompt (architecture,
bug-hunt, ROS topology, performance), and returns a structured explanation.
"""

from __future__ import annotations

import re

from fastapi import APIRouter, HTTPException

from ..llm import get_llm_client
from ..llm.client import LLMError
from ..schemas import ExplainRequest, ExplainResponse

router = APIRouter()

_FOCUS_PROMPTS = {
    "architecture": (
        "You are a senior ROS2 architect. Explain the structure of the provided code: "
        "node graph, topics, services, lifecycle, executors. Output a short prose summary "
        "followed by 5-8 bullet points of key insights."
    ),
    "bug-hunt": (
        "You are a robotics SRE. Look for likely bugs, race conditions, missing QoS, "
        "incorrect callback group usage, and unhandled exceptions. Output prose then bullets."
    ),
    "ros-topology": (
        "You are a ROS2 graph specialist. List every publisher, subscriber, service, action, "
        "and parameter; infer message types when possible. Output prose then bullets."
    ),
    "performance": (
        "You are a real-time robotics perf engineer. Identify hot paths, copies, blocking I/O, "
        "and misuse of single-threaded executors. Output prose then bullets."
    ),
}


@router.post("", response_model=ExplainResponse)
async def explain(req: ExplainRequest) -> ExplainResponse:
    """Explain a robotics code snippet from the requested angle."""
    llm = get_llm_client()
    system = _FOCUS_PROMPTS[req.focus]
    user = (
        f"File: {req.filename or 'unknown'} (language={req.language or 'auto'})\n\n"
        f"```\n{req.code}\n```\n\n"
        "Return prose first, then a line `---` then the bullet points."
    )
    try:
        text = await llm.complete(
            [{"role": "system", "content": system}, {"role": "user", "content": user}],
            temperature=0.2,
        )
    except LLMError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc

    explanation, bullets = _split_explanation(text)
    return ExplainResponse(explanation=explanation, bullets=bullets)


def _split_explanation(text: str) -> tuple[str, list[str]]:
    parts = re.split(r"\n-{3,}\n", text, maxsplit=1)
    prose = parts[0].strip()
    bullets: list[str] = []
    if len(parts) > 1:
        for line in parts[1].splitlines():
            stripped = line.strip().lstrip("-*").strip()
            if stripped:
                bullets.append(stripped)
    return prose, bullets
