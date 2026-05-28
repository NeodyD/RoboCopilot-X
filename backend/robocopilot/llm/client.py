"""Thin OpenAI-compatible LLM client with streaming support.

We deliberately avoid taking a hard dependency on a single vendor SDK. Any
provider that speaks the OpenAI ``/v1/chat/completions`` protocol works,
including:

- OpenAI
- Azure OpenAI (with ``base_url`` adjusted)
- Ollama (``http://host:11434/v1``)
- vLLM (``http://host:8000/v1``)
- Together / DeepSeek / Qwen DashScope-compatible

The client supports two execution modes:

1. :meth:`LLMClient.complete` — blocking, returns a single string
2. :meth:`LLMClient.stream`   — async generator yielding text deltas

Retries are implemented with ``tenacity`` and respect HTTP 429 / 5xx.
"""

from __future__ import annotations

import json
from collections.abc import AsyncIterator, Sequence
from dataclasses import dataclass
from functools import lru_cache
from typing import Any

import httpx
from tenacity import (
    retry,
    retry_if_exception_type,
    stop_after_attempt,
    wait_exponential,
)

from ..config import Settings, get_settings
from ..logging import get_logger

log = get_logger("llm")


@dataclass(slots=True)
class LLMMessage:
    role: str
    content: str

    def as_dict(self) -> dict[str, str]:
        return {"role": self.role, "content": self.content}


class LLMError(RuntimeError):
    """Raised on irrecoverable LLM provider errors."""


class LLMClient:
    """OpenAI-compatible streaming client.

    Args:
        settings: Optional override. Falls back to the process-wide settings.
    """

    def __init__(self, settings: Settings | None = None) -> None:
        self._s = settings or get_settings()
        self._client = httpx.AsyncClient(
            base_url=self._s.llm_api_base.rstrip("/"),
            timeout=httpx.Timeout(self._s.llm_timeout_s),
            headers=self._auth_headers(),
        )

    # ------------------------------------------------------------------
    # Public API
    # ------------------------------------------------------------------

    async def complete(
        self,
        messages: Sequence[LLMMessage | dict[str, str]],
        *,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> str:
        """Run a non-streaming completion and return the assistant text."""
        payload = self._build_payload(messages, model, temperature, max_tokens, stream=False)
        data = await self._post_json("/chat/completions", payload)
        try:
            return data["choices"][0]["message"]["content"]  # type: ignore[no-any-return]
        except (KeyError, IndexError) as exc:
            raise LLMError(f"Malformed completion response: {data!r}") from exc

    async def stream(
        self,
        messages: Sequence[LLMMessage | dict[str, str]],
        *,
        model: str | None = None,
        temperature: float | None = None,
        max_tokens: int | None = None,
    ) -> AsyncIterator[str]:
        """Yield text deltas from the LLM's SSE stream."""
        payload = self._build_payload(messages, model, temperature, max_tokens, stream=True)
        async with self._client.stream("POST", "/chat/completions", json=payload) as resp:
            if resp.status_code >= 400:  # noqa: PLR2004
                body = await resp.aread()
                raise LLMError(f"LLM HTTP {resp.status_code}: {body.decode(errors='ignore')}")
            async for line in resp.aiter_lines():
                if not line or not line.startswith("data:"):
                    continue
                chunk = line[5:].strip()
                if chunk in ("", "[DONE]"):
                    if chunk == "[DONE]":
                        break
                    continue
                try:
                    obj = json.loads(chunk)
                    delta = obj["choices"][0]["delta"].get("content")
                except (json.JSONDecodeError, KeyError, IndexError):
                    log.debug(f"Skipping unparseable SSE chunk: {chunk!r}")
                    continue
                if delta:
                    yield delta

    async def aclose(self) -> None:
        await self._client.aclose()

    # ------------------------------------------------------------------
    # Internals
    # ------------------------------------------------------------------

    def _auth_headers(self) -> dict[str, str]:
        headers = {"Content-Type": "application/json"}
        if self._s.llm_api_key:
            headers["Authorization"] = f"Bearer {self._s.llm_api_key}"
        return headers

    def _build_payload(
        self,
        messages: Sequence[LLMMessage | dict[str, str]],
        model: str | None,
        temperature: float | None,
        max_tokens: int | None,
        *,
        stream: bool,
    ) -> dict[str, Any]:
        return {
            "model": model or self._s.llm_model,
            "messages": [m.as_dict() if isinstance(m, LLMMessage) else m for m in messages],
            "temperature": self._s.llm_temperature if temperature is None else temperature,
            "max_tokens": max_tokens or self._s.llm_max_tokens,
            "stream": stream,
        }

    @retry(
        stop=stop_after_attempt(3),
        wait=wait_exponential(min=0.5, max=4.0),
        retry=retry_if_exception_type((httpx.TransportError, httpx.HTTPStatusError)),
        reraise=True,
    )
    async def _post_json(self, path: str, payload: dict[str, Any]) -> dict[str, Any]:
        resp = await self._client.post(path, json=payload)
        if resp.status_code >= 500 or resp.status_code == 429:  # noqa: PLR2004
            resp.raise_for_status()
        if resp.status_code >= 400:  # noqa: PLR2004
            raise LLMError(f"LLM HTTP {resp.status_code}: {resp.text}")
        return resp.json()  # type: ignore[no-any-return]


@lru_cache(maxsize=1)
def get_llm_client() -> LLMClient:
    """Return a process-wide cached :class:`LLMClient`."""
    return LLMClient()
