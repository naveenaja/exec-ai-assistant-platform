"""Async Groq API client (OpenAI-compatible chat completions)."""

import asyncio
from typing import Any

import httpx

from app.core.config import settings
from app.core.exceptions import GroqRateLimitError, LLMAnalysisError
from app.core.logging import get_logger

logger = get_logger(__name__)

GROQ_API_BASE = "https://api.groq.com/openai/v1"
GROQ_RATE_LIMIT_RETRIES = 2
GROQ_RATE_LIMIT_RETRY_DELAY = 20


class GroqClient:
    """Thin async wrapper around Groq chat completions."""

    def __init__(self) -> None:
        self._api_key = settings.groq_api_key
        self._model = settings.groq_model
        self._timeout = settings.groq_timeout_seconds

    async def chat_completion(
        self,
        messages: list[dict[str, str]],
        *,
        temperature: float = 0.1,
        json_mode: bool = True,
        max_tokens: int | None = None,
    ) -> str:
        if not self._api_key:
            raise LLMAnalysisError("Groq API key is not configured")

        payload: dict[str, Any] = {
            "model": self._model,
            "messages": messages,
            "temperature": temperature,
        }
        if max_tokens is not None:
            payload["max_tokens"] = max_tokens
        if json_mode:
            payload["response_format"] = {"type": "json_object"}

        headers = {
            "Authorization": f"Bearer {self._api_key}",
            "Content-Type": "application/json",
        }

        for attempt in range(GROQ_RATE_LIMIT_RETRIES + 1):
            async with httpx.AsyncClient(timeout=self._timeout) as client:
                response = await client.post(
                    f"{GROQ_API_BASE}/chat/completions",
                    headers=headers,
                    json=payload,
                )

            if response.status_code == 429:
                logger.warning(
                    "groq_rate_limit",
                    attempt=attempt + 1,
                    max_attempts=GROQ_RATE_LIMIT_RETRIES + 1,
                )
                if attempt < GROQ_RATE_LIMIT_RETRIES:
                    await asyncio.sleep(GROQ_RATE_LIMIT_RETRY_DELAY)
                    continue
                raise GroqRateLimitError()

            if response.status_code >= 400:
                logger.error(
                    "groq_api_error",
                    status_code=response.status_code,
                    detail=response.text,
                )
                raise LLMAnalysisError(f"Groq API request failed: {response.status_code}")

            data = response.json()
            try:
                content = data["choices"][0]["message"]["content"]
            except (KeyError, IndexError, TypeError) as exc:
                raise LLMAnalysisError("Unexpected Groq API response format") from exc

            if not content:
                raise LLMAnalysisError("Groq returned empty response")

            return str(content)

        raise GroqRateLimitError()
