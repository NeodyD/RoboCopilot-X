"""Base classes shared by all robotics generators.

The two-phase pattern:

    NL prompt ──► [LLM extracts spec] ──► [Jinja2 templates] ──► artifacts

The LLM is *only* asked to produce a structured JSON spec — never raw code.
This dramatically reduces hallucination on framework-specific syntax (URDF,
ROS2 setup.py, MoveIt2 PlannerInterface, etc.).
"""

from __future__ import annotations

import json
import re
from abc import ABC, abstractmethod
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, ClassVar

from jinja2 import Environment, FileSystemLoader, StrictUndefined, select_autoescape

from ..llm import LLMClient, get_llm_client
from ..logging import get_logger

log = get_logger("generators")

# Repository root inferred from this file's location.
REPO_ROOT = Path(__file__).resolve().parents[3]
TEMPLATE_ROOT = REPO_ROOT / "ros_templates"
ISAAC_TEMPLATE_ROOT = REPO_ROOT / "isaac_templates"
PROMPT_ROOT = REPO_ROOT / "prompts"


@dataclass(slots=True)
class GeneratorResult:
    """Output of a generator run."""

    artifacts: list[dict[str, str]] = field(default_factory=list)
    summary: str = ""
    notes: list[str] = field(default_factory=list)

    def add(self, path: str, content: str, language: str = "plaintext") -> None:
        self.artifacts.append({"path": path, "content": content, "language": language})


class RoboticsGenerator(ABC):
    """Abstract base for all robotics codegen generators.

    Subclasses must define:
        - :pyattr:`name`             — short identifier (e.g. ``ros2_node``)
        - :pyattr:`template_dir`     — sub-path under ``ros_templates``/``isaac_templates``
        - :pyattr:`prompt_file`      — markdown system prompt under ``prompts/``
        - :pymeth:`render`           — turn a parsed spec into artifacts
    """

    name: ClassVar[str] = "base"
    template_dir: ClassVar[Path] = TEMPLATE_ROOT
    prompt_file: ClassVar[str] = ""

    def __init__(self, llm: LLMClient | None = None) -> None:
        self._llm = llm or get_llm_client()
        self._env = Environment(
            loader=FileSystemLoader(str(self.template_dir)),
            autoescape=select_autoescape(
                disabled_extensions=("py", "xml", "txt", "md", "yaml", "yml")
            ),
            undefined=StrictUndefined,
            keep_trailing_newline=True,
            trim_blocks=True,
            lstrip_blocks=True,
        )

    # ------------------------------------------------------------------
    # Public entry-points
    # ------------------------------------------------------------------

    async def run(self, prompt: str, options: dict[str, Any] | None = None) -> GeneratorResult:
        """Top-level pipeline: prompt → spec → artifacts."""
        spec = await self.extract_spec(prompt, options or {})
        result = self.render(spec)
        result.summary = (
            result.summary or f"Generated {len(result.artifacts)} files for {self.name}"
        )
        return result

    async def extract_spec(self, prompt: str, options: dict[str, Any]) -> dict[str, Any]:
        """Use the LLM to extract a structured JSON spec from natural language."""
        system_prompt = self._load_system_prompt()
        user_msg = (
            f"User request:\n{prompt}\n\n"
            f"Options (may be empty): {json.dumps(options)}\n\n"
            "Respond with ONLY a single JSON object matching the schema in the system prompt."
        )
        raw = await self._llm.complete(
            [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_msg},
            ],
            temperature=0.1,
        )
        return self._parse_json(raw)

    # ------------------------------------------------------------------
    # Hooks
    # ------------------------------------------------------------------

    @abstractmethod
    def render(self, spec: dict[str, Any]) -> GeneratorResult:
        """Render a parsed spec into files. Must be deterministic."""

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _load_system_prompt(self) -> str:
        path = PROMPT_ROOT / self.prompt_file
        if not path.exists():
            log.warning(f"Prompt file not found: {path}")
            return f"You produce a JSON spec for {self.name}."
        return path.read_text(encoding="utf-8")

    @staticmethod
    def _parse_json(text: str) -> dict[str, Any]:
        """Extract the first JSON object from LLM output, tolerating fences."""
        match = re.search(r"\{.*\}", text, re.S)
        if not match:
            raise ValueError(f"LLM did not return JSON: {text[:200]!r}")
        return json.loads(match.group(0))  # type: ignore[no-any-return]

    def _render_template(self, template_name: str, context: dict[str, Any]) -> str:
        return self._env.get_template(template_name).render(**context)
