"""LangGraph wiring: Planner → Executor → Critic → Validator.

Loop control: if the Critic returns ``VERDICT=RETRY`` and we have not yet
exhausted ``max_iterations``, we cycle back to the Planner. Otherwise we
fall through to the Validator and END.
"""

from __future__ import annotations

from langgraph.graph import END, START, StateGraph

from .nodes import critic, executor, planner, validator
from .state import AgentState


def _route_after_critic(state: AgentState) -> str:
    critique = state.get("critique", "") or ""
    if critique.upper().startswith("VERDICT=OK"):
        return "validator"
    if state.get("iteration", 0) >= state.get("max_iterations", 3):
        return "validator"
    return "planner"


def build_graph(max_iterations: int = 3):  # type: ignore[no-untyped-def]
    """Compile and return the LangGraph state graph.

    Args:
        max_iterations: Upper bound on planner→critic loops before forced exit.
    """
    graph = StateGraph(AgentState)
    graph.add_node("planner", planner)
    graph.add_node("executor", executor)
    graph.add_node("critic", critic)
    graph.add_node("validator", validator)

    graph.add_edge(START, "planner")
    graph.add_edge("planner", "executor")
    graph.add_edge("executor", "critic")
    graph.add_conditional_edges(
        "critic",
        _route_after_critic,
        {"planner": "planner", "validator": "validator"},
    )
    graph.add_edge("validator", END)

    compiled = graph.compile()
    compiled.max_iterations = max_iterations  # type: ignore[attr-defined]
    return compiled


__all__ = ["build_graph", "AgentState"]