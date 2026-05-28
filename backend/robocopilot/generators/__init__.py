"""Deterministic robotics codegen.

Each generator combines:

1. A *prompt-template* (NL → structured spec, via the LLM)
2. A *Jinja2 template bundle* (structured spec → files)

This split keeps generators deterministic and unit-testable while still
benefiting from an LLM-driven planning step.
"""

from .base import GeneratorResult, RoboticsGenerator
from .isaac_sim import IsaacSceneGenerator
from .moveit2 import MoveIt2Generator
from .nav2 import Nav2BTGenerator
from .ros2_node import ROS2NodeGenerator
from .urdf import URDFGenerator
from .xacro import XacroGenerator

__all__ = [
    "GeneratorResult",
    "IsaacSceneGenerator",
    "MoveIt2Generator",
    "Nav2BTGenerator",
    "ROS2NodeGenerator",
    "RoboticsGenerator",
    "URDFGenerator",
    "XacroGenerator",
]
