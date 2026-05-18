"""LangGraph node implementations: planner, executor, critic, validator."""

from __future__ import annotations

import json
from typing import Any

from robocopilot.llm import get_llm_client
from robocopilot.logging import get_logger

from .state import AgentState, PlanStep, ToolCallResult
from .tools import REGISTRY

log = get_logger("agents.nodes")


# ---------------------------------------------------------------------------
# Planner
# ---------------------------------------------------------------------------

_PLANNER_SYSTEM = """You are the Planner for RoboCopilot-X, an LLM robotics copilot.

You receive a robotics engineering request and a list of available tools.
Output a JSON object with this shape:

    {"plan": [{"tool": "<tool_name>", "args": {...}, "reason": "<why>"}, ...]}

Rules:
- Each step must call exactly one registered tool.
- Generator tools (`generate_*`) accept `prompt` (string) and optional `options`.
- `workspace_write` accepts `files` (list of {path, content}) and optional `subdir`.
- Keep the plan minimal: 1-3 steps is typical.
- Never invent tool names. Stick to the provided registry.
"""


async def planner(state: AgentState) -> dict[str, Any]:
    tools_desc = "\n".join(f"- {t.name}: {t.description}" for t in REGISTRY.values())
    llm = get_llm_client()
    user_msg = (
        f"User request:\n{state['user_request']}\n\n"
        f"Available tools:\n{tools_desc}\n\n"
        "Respond with the JSON plan only."
    )
    raw = await llm.complete(
        [
            {"role": "system", "content": _PLANNER_SYSTEM},
            {"role": "user", "content": user_msg},
        ],
        temperature=0.1,
    )
    try:
        plan_obj = json.loads(raw[raw.index("{"): raw.rindex("}") + 1])
        plan: list[PlanStep] = plan_obj.get("plan", [])
    except (ValueError, json.JSONDecodeError) as exc:
        log.warning("Planner produced unparseable JSON: {}. Falling back to empty plan.", exc)
        plan = []
    log.info("Planner produced {} step(s)", len(plan))
    return {"plan": plan, "iteration": state.get("iteration", 0) + 1}


# ---------------------------------------------------------------------------
# Executor
# ---------------------------------------------------------------------------


async def executor(state: AgentState) -> dict[str, Any]:
    results: list[ToolCallResult] = list(state.get("tool_results", []))
    for step in state.get("plan", []):
        tool = REGISTRY.get(step["tool"])
        if tool is None:
            results.append(ToolCallResult(
                tool=step["tool"], ok=False, output={}, error="unknown tool",
            ))
            continue
        res = await tool.run(**step.get("args", {}))
        results.append(ToolCallResult(
            tool=step["tool"], ok=res.ok, output=res.output, error=res.error,
        ))
        log.info("Executor ran {} ok={}", step["tool"], res.ok)
    return {"tool_results": results}


# ---------------------------------------------------------------------------
# Critic
# ---------------------------------------------------------------------------

_CRITIC_SYSTEM = (
    "You are the Critic. Review the tool outputs. If they fully satisfy the user "
    "request, reply with: VERDICT=OK followed by a 1-2 sentence summary. Otherwise "
    "reply with: VERDICT=RETRY followed by what is missing."
)


async def critic(state: AgentState) -> dict[str, Any]:
    llm = get_llm_client()
    msg = (
        f"User wanted: {state['user_request']}\n\n"
        f"Tool results:\n{json.dumps(state.get('tool_results', []), default=str)[:6000]}\n"
    )
    text = await llm.complete(
        [{"role": "system", "content": _CRITIC_SYSTEM}, {"role": "user", "content": msg}],
        temperature=0.1,
    )
    return {"critique": text}


# ---------------------------------------------------------------------------
# Validator
# ---------------------------------------------------------------------------


async def validator(state: AgentState) -> dict[str, Any]:
    """Deterministic post-checks (extension point — currently summarizes)."""
    results = state.get("tool_results", [])
    artifact_count = sum(
        len(r["output"].get("artifacts", [])) for r in results if r.get("ok")
    )
    summary = (
        f"Produced {artifact_count} artifacts across {len(results)} tool call(s). "
        f"Critique: {state.get('critique', '(none)')[:200]}"
    )
    return {"final_summary": summary}