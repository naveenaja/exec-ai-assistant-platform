"""AI task extraction service using Groq LLM."""

import json

from app.core.exceptions import LLMAnalysisError
from app.core.logging import get_logger
from app.integrations.groq.client import GroqClient
from app.schemas.task_extraction import (
    LLMTaskExtractionResult,
    TaskExtractionRequest,
    TaskExtractionResponse,
)

logger = get_logger(__name__)

MAX_EMAIL_BODY_CHARS = 2000
MAX_EXTRACTION_TOKENS = 500

SYSTEM_PROMPT = """You are an executive AI assistant extracting actionable tasks from emails.

Return ONLY valid JSON with this structure:
{
  "tasks": [
    {
      "task": "Clear action item description",
      "priority": "HIGH" | "MEDIUM" | "LOW",
      "deadline": "Deadline if stated, otherwise null"
    }
  ]
}

Rules:
- Extract only explicit or clearly implied action items for the recipient
- priority HIGH: urgent, same-day/week, investors, key clients, blockers
- priority MEDIUM: important with flexible timing
- priority LOW: nice-to-have, FYI follow-ups
- deadline: use the exact phrase or date from the email, or null if none
- Return an empty tasks array if no actionable items exist
- Do not include markdown or extra keys"""


class TaskExtractionService:
    """Extracts actionable tasks from email content via Groq."""

    def __init__(self, groq_client: GroqClient | None = None) -> None:
        self._groq = groq_client or GroqClient()

    async def extract_tasks(self, payload: TaskExtractionRequest) -> TaskExtractionResponse:
        truncated_body = self._truncate_body(payload.body)
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {
                "role": "user",
                "content": (
                    f"From: {payload.sender}\n"
                    f"Subject: {payload.subject}\n\n"
                    f"{truncated_body}"
                ),
            },
        ]

        raw_response = await self._groq.chat_completion(
            messages,
            temperature=0.1,
            json_mode=True,
            max_tokens=MAX_EXTRACTION_TOKENS,
        )

        try:
            parsed = json.loads(raw_response)
            result = LLMTaskExtractionResult.model_validate(parsed)
        except (json.JSONDecodeError, ValueError) as exc:
            logger.error("task_extraction_parse_failed", error=str(exc))
            raise LLMAnalysisError("Failed to parse task extraction response from Groq") from exc

        logger.info(
            "tasks_extracted",
            subject=payload.subject[:80],
            task_count=len(result.tasks),
        )
        return TaskExtractionResponse(tasks=result.tasks)

    @staticmethod
    def _truncate_body(body: str, limit: int = MAX_EMAIL_BODY_CHARS) -> str:
        if len(body) <= limit:
            return body
        return body[:limit].rstrip() + "..."
