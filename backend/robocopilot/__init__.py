"""RoboCopilot-X backend package.

An LLM-powered robotics development copilot for ROS2 and embodied AI workflows.

Public surfaces:
    - :mod:`robocopilot.main`        — FastAPI application factory
    - :mod:`robocopilot.api`         — versioned HTTP routes
    - :mod:`robocopilot.generators`  — deterministic codegen templates
    - :mod:`robocopilot.llm`         — provider-agnostic LLM client
"""

__version__ = "0.2.0"
__all__ = ["__version__"]
