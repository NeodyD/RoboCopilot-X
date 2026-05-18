"""RoboCopilot-X agent package.

Exports the :func:`build_graph` factory used by the backend to instantiate
the LangGraph orchestration graph.
"""

from .graph import AgentState, build_graph

__all__ = ["AgentState", "build_graph"]