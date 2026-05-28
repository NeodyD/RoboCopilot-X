"""Application configuration.

All runtime configuration is sourced from environment variables (or a `.env`
file at the repository root). Type-safe access is provided through a single
``Settings`` singleton.

Example:
    >>> from robocopilot.config import get_settings
    >>> get_settings().llm_model
    'gpt-4o-mini'
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import Field, field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict

LLMProvider = Literal["openai", "azure", "ollama", "vllm", "together", "deepseek", "qwen"]


class Settings(BaseSettings):
    """Strongly-typed application settings.

    Environment variables are read with the corresponding upper-case name; see
    ``.env.example`` for the canonical list.
    """

    model_config = SettingsConfigDict(
        env_file=(".env", "../.env"),
        env_file_encoding="utf-8",
        case_sensitive=False,
        extra="ignore",
    )

    # ---- LLM ----------------------------------------------------------
    llm_provider: LLMProvider = "openai"
    llm_model: str = "gpt-4o-mini"
    llm_api_base: str = "https://api.openai.com/v1"
    llm_api_key: str = Field(default="", repr=False)
    llm_temperature: float = 0.2
    llm_max_tokens: int = 4096
    llm_timeout_s: float = 120.0

    # ---- Server ------------------------------------------------------
    robocopilot_host: str = "0.0.0.0"
    robocopilot_port: int = 8000
    robocopilot_log_level: str = "INFO"
    robocopilot_cors_origins: str = "http://localhost:3000"

    # ---- Workspace ---------------------------------------------------
    robocopilot_workspace_dir: Path = Path("/workspace")
    robocopilot_max_workspace_mb: int = 512

    # ---- Agent -------------------------------------------------------
    robocopilot_agent_max_steps: int = 18
    robocopilot_agent_enable_critic: bool = True
    robocopilot_agent_enable_lint: bool = True

    # ---- Telemetry ---------------------------------------------------
    otel_exporter_otlp_endpoint: str = ""
    robocopilot_telemetry_opt_in: bool = False

    # ---- RAG (v0.2) -------------------------------------------------
    robocopilot_rag_max_file_bytes: int = 512_000
    robocopilot_rag_auto_index: bool = False  # auto-index on workspace write

    # ---- Sim validation (v0.2) ---------------------------------------
    robocopilot_sim_gazebo_timeout_s: int = 60
    robocopilot_sim_isaac_timeout_s: int = 120
    robocopilot_sim_isaac_max_frames: int = 100

    @field_validator("robocopilot_cors_origins")
    @classmethod
    def _validate_origins(cls, v: str) -> str:
        return v.strip() or "*"

    @property
    def cors_origins_list(self) -> list[str]:
        return [o.strip() for o in self.robocopilot_cors_origins.split(",") if o.strip()]


@lru_cache(maxsize=1)
def get_settings() -> Settings:
    """Return the process-wide cached :class:`Settings` instance."""
    return Settings()
