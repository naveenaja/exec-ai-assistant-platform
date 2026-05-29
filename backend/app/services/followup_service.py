"""Smart follow-up detection service using Gmail and Groq."""

import json
from datetime import datetime, timezone

from app.core.exceptions import LLMAnalysisError
from app.core.logging import get_logger
from app.integrations.groq.client import GroqClient
from app.models.user import User
from app.schemas.followup import (
    FollowUpItem,
    FollowUpResponse,
    LLMFollowUpBatchResult,
)
from app.schemas.gmail import EmailMessage
from app.services.gmail_service import GmailService

logger = get_logger(__name__)

DEFAULT_EMAIL_LIMIT = 10
MAX_BODY_CHARS = 500
CLASSIFICATION_MAX_TOKENS = 600

EXCLUDED_LABELS = {"SPAM", "TRASH", "CATEGORY_PROMOTIONS", "CATEGORY_SOCIAL"}

SYSTEM_PROMPT = """You are an executive AI assistant detecting emails that need a follow-up reply.

Given a list of incoming emails, classify each for follow-up necessity.

Return ONLY valid JSON:
{
  "results": [
    {
      "index": 0,
      "needs_follow_up": true,
      "priority": "HIGH" | "MEDIUM" | "LOW",
      "recommendation": "Brief action recommendation"
    }
  ]
}

Rules:
- needs_follow_up true: email asks a question, requests decision, meeting, approval, or awaits response
- needs_follow_up false: FYI, newsletters, automated notifications, no response expected
- HIGH: urgent, time-sensitive, investors, key clients, explicit deadline
- MEDIUM: important but flexible timing
- LOW: low urgency acknowledgment or courtesy reply
- Include one result per email index provided
- Recommendations must be one concise sentence"""


class FollowUpService:
    """Detects emails requiring follow-up using heuristics and Groq classification."""

    def __init__(
        self,
        gmail_service: GmailService,
        groq_client: GroqClient | None = None,
    ) -> None:
        self._gmail_service = gmail_service
        self._groq = groq_client or GroqClient()

    async def detect_followups(
        self,
        user: User,
        limit: int = DEFAULT_EMAIL_LIMIT,
    ) -> FollowUpResponse:
        logger.info("followup_detection_started", user_id=str(user.id), limit=limit)

        email_list = await self._gmail_service.fetch_latest_emails(user, limit=limit)
        connection = await self._gmail_service.get_connection_status(user)
        user_email = (connection.google_email or "").lower()

        candidates = self._filter_candidates(email_list.emails, user_email)
        if not candidates:
            logger.info("followup_detection_complete", user_id=str(user.id), count=0)
            return FollowUpResponse(follow_ups=[])

        classifications = await self._classify_with_groq(candidates)
        follow_ups = self._build_follow_up_items(candidates, classifications)

        logger.info(
            "followup_detection_complete",
            user_id=str(user.id),
            candidates=len(candidates),
            follow_ups=len(follow_ups),
        )
        return FollowUpResponse(follow_ups=follow_ups)

    def _filter_candidates(
        self,
        emails: list[EmailMessage],
        user_email: str,
    ) -> list[tuple[EmailMessage, int]]:
        candidates: list[tuple[EmailMessage, int]] = []

        for email in emails:
            if self._should_skip(email, user_email):
                continue

            days = self._days_pending(email.received_at)
            labels = set(email.labels)

            is_unread = "UNREAD" in labels
            is_inbox = "INBOX" in labels
            likely_unanswered = is_inbox and days >= 1

            if is_unread or likely_unanswered:
                candidates.append((email, days))

        return candidates

    @staticmethod
    def _should_skip(email: EmailMessage, user_email: str) -> bool:
        labels = set(email.labels)

        if labels & EXCLUDED_LABELS:
            return True
        if "SENT" in labels and "INBOX" not in labels:
            return True
        if not email.received_at:
            return True

        sender = (email.sender or "").lower()
        if user_email and user_email in sender:
            return True

        return False

    @staticmethod
    def _days_pending(received_at: datetime | None) -> int:
        if received_at is None:
            return 0
        now = datetime.now(timezone.utc)
        if received_at.tzinfo is None:
            received_at = received_at.replace(tzinfo=timezone.utc)
        return max(0, (now - received_at).days)

    async def _classify_with_groq(
        self,
        candidates: list[tuple[EmailMessage, int]],
    ) -> LLMFollowUpBatchResult:
        email_payload = []
        for index, (email, days) in enumerate(candidates):
            body_preview = (email.snippet or "")[:MAX_BODY_CHARS]
            email_payload.append(
                {
                    "index": index,
                    "subject": email.subject or "(no subject)",
                    "sender": email.sender or "Unknown",
                    "days_pending": days,
                    "labels": email.labels,
                    "snippet": body_preview,
                },
            )

        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps({"emails": email_payload})},
        ]

        raw_response = await self._groq.chat_completion(
            messages,
            temperature=0.1,
            json_mode=True,
            max_tokens=CLASSIFICATION_MAX_TOKENS,
        )

        try:
            parsed = json.loads(raw_response)
            return LLMFollowUpBatchResult.model_validate(parsed)
        except (json.JSONDecodeError, ValueError) as exc:
            logger.error("followup_classification_parse_failed", error=str(exc))
            raise LLMAnalysisError(
                "Failed to parse follow-up classification from Groq",
            ) from exc

    @staticmethod
    def _build_follow_up_items(
        candidates: list[tuple[EmailMessage, int]],
        batch: LLMFollowUpBatchResult,
    ) -> list[FollowUpItem]:
        classification_map = {item.index: item for item in batch.results}
        follow_ups: list[FollowUpItem] = []

        for index, (email, days) in enumerate(candidates):
            classification = classification_map.get(index)
            if classification is None or not classification.needs_follow_up:
                continue

            priority = classification.priority.upper()
            if priority not in {"HIGH", "MEDIUM", "LOW"}:
                priority = "MEDIUM"

            follow_ups.append(
                FollowUpItem(
                    subject=email.subject or "(no subject)",
                    sender=email.sender or "Unknown",
                    priority=priority,
                    days_pending=days,
                    recommendation=classification.recommendation,
                ),
            )

        follow_ups.sort(
            key=lambda item: (
                {"HIGH": 0, "MEDIUM": 1, "LOW": 2}.get(item.priority, 1),
                -item.days_pending,
            ),
        )
        return follow_ups
