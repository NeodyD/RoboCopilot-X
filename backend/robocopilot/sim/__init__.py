"""Sim-in-the-loop validation for generated ROS2 nodes.

Provides smoke-test runners for Gazebo Fortress and Isaac Sim that can
validate generated code before presenting it to the user.
"""

from .runner import SimValidationRunner, ValidationResult

__all__ = ["SimValidationRunner", "ValidationResult"]
