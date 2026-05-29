"""AI auto-reply generator using Groq LLM."""

import re
from typing import Literal

from app.core.exceptions import LLMAnalysisError
from app.core.logging import get_logger
from app.integrations.groq.client import GroqClient

logger = get_logger(__name__)

ReplyTone = Literal["Professional", "Executive", "Technical", "Sales", "Investor"]

SUPPORTED_TONES: frozenset[str] = frozenset(
    {"Professional", "Executive", "Technical", "Sales", "Investor"},
)

MAX_EMAIL_BODY_CHARS = 2000
MAX_REPLY_TOKENS = 500

TONE_HINTS: dict[str, str] = {
    "Professional": "Polished business tone.",
    "Executive": "Senior executive: concise, decisive, strategic.",
    "Technical": "Precise technical tone for engineering teams.",
    "Sales": "Persuasive, value-focused commercial tone.",
    "Investor": "Strategic tone for investors and board members.",
}

SYSTEM_PROMPT = (
    "Draft a ready-to-send email reply for a business executive. "
    "Be clear and concise. Return ONLY the email body — no markdown, labels, or commentary."
)


def _build_system_prompt(tone: ReplyTone) -> str:
    return f"{SYSTEM_PROMPT} Tone: {tone}. {TONE_HINTS[tone]}"


def _truncate_body(body: str, limit: int = MAX_EMAIL_BODY_CHARS) -> str:
    if len(body) <= limit:
        return body
    return body[:limit].rstrip() + "..."


def _build_user_prompt(subject: str, sender: str, body: str) -> str:
    truncated = _truncate_body(body)
    return f"From: {sender}\nSubject: {subject}\n\n{truncated}"


def _strip_markdown(text: str) -> str:
    """Remove common markdown artifacts from LLM output."""
    cleaned = text.strip()
    cleaned = re.sub(r"^```[\w]*\n?", "", cleaned)
    cleaned = re.sub(r"\n?```$", "", cleaned)
    cleaned = re.sub(r"\*\*(.+?)\*\*", r"\1", cleaned)
    cleaned = re.sub(r"^#{1,6}\s+", "", cleaned, flags=re.MULTILINE)
    cleaned = re.sub(r"^[-*]\s+", "", cleaned, flags=re.MULTILINE)
    return cleaned.strip()


class AIReplyService:
    """Generates executive email reply drafts via Groq."""

    def __init__(self, groq_client: GroqClient | None = None) -> None:
        self._groq = groq_client or GroqClient()

    async def generate_reply(
        self,
        subject: str,
        sender: str,
        body: str,
        tone: str = "Professional",
    ) -> str:
        if tone not in SUPPORTED_TONES:
            raise LLMAnalysisError(
                f"Unsupported tone '{tone}'. "
                f"Use one of: {', '.join(sorted(SUPPORTED_TONES))}",
            )

        messages = [
            {"role": "system", "content": _build_system_prompt(tone)},  # type: ignore[arg-type]
            {"role": "user", "content": _build_user_prompt(subject, sender, body)},
        ]

        raw_reply = await self._groq.chat_completion(
            messages,
            temperature=0.4,
            json_mode=False,
            max_tokens=MAX_REPLY_TOKENS,
        )
        reply = _strip_markdown(raw_reply)

        if not reply:
            raise LLMAnalysisError("Groq returned an empty reply draft")

        logger.info("ai_reply_generated", tone=tone, subject=subject[:80])
        return reply
