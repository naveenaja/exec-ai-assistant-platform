"""AI opportunity detection service using Gmail and Groq."""

import asyncio
import json
import re

from app.core.exceptions import GroqRateLimitError, LLMAnalysisError
from app.core.logging import get_logger
from app.integrations.groq.client import GroqClient
from app.models.user import User
from app.schemas.gmail import EmailMessage
from app.schemas.opportunity import (
    LLMSingleOpportunityResult,
    OpportunityItem,
    OpportunityResponse,
    OpportunityType,
)
from app.services.gmail_service import GmailService

logger = get_logger(__name__)

DEFAULT_EMAIL_LIMIT = 10
MAX_CONTENT_CHARS = 500
CLASSIFICATION_MAX_TOKENS = 300
MIN_OPPORTUNITY_SCORE = 30
MAX_CONCURRENT_CLASSIFICATIONS = 5

VALID_OPPORTUNITY_TYPES = {item.value for item in OpportunityType}

EXCLUDED_LABELS = {"SPAM", "TRASH", "CATEGORY_PROMOTIONS"}

DEFAULT_CLASSIFICATION = LLMSingleOpportunityResult(
    opportunity_type=OpportunityType.NETWORKING.value,
    score=50,
    recommendation="Review manually",
    is_opportunity=True,
)

SYSTEM_PROMPT = """You are an executive AI detecting business opportunities in a single email.

Return ONLY a valid JSON object with exactly these keys:
{
  "opportunity_type": "Recruitment" | "Client Opportunity" | "Investor Discussion" | "Strategic Partnership" | "Networking" | "Business Opportunity",
  "score": 0-100,
  "recommendation": "One concise executive action recommendation"
}

Rules:
- No markdown, no code fences, no extra keys, no explanation
- score 0-29 means low-value; still return valid JSON
- recommendation must be one actionable sentence"""


class OpportunityService:
    """Detects business opportunities in Gmail messages via Groq AI."""

    def __init__(
        self,
        gmail_service: GmailService,
        groq_client: GroqClient | None = None,
    ) -> None:
        self._gmail_service = gmail_service
        self._groq = groq_client or GroqClient()

    async def detect_opportunities(
        self,
        user: User,
        limit: int = DEFAULT_EMAIL_LIMIT,
    ) -> OpportunityResponse:
        logger.info("opportunity_detection_started", user_id=str(user.id), limit=limit)

        email_list = await self._gmail_service.fetch_latest_emails(user, limit=limit)
        connection = await self._gmail_service.get_connection_status(user)
        user_email = (connection.google_email or "").lower()

        candidates = self._filter_emails(email_list.emails, user_email)
        if not candidates:
            logger.info("opportunity_detection_complete", user_id=str(user.id), count=0)
            return OpportunityResponse(opportunities=[])

        semaphore = asyncio.Semaphore(MAX_CONCURRENT_CLASSIFICATIONS)

        async def classify_one(email: EmailMessage) -> OpportunityItem | None:
            async with semaphore:
                classification = await self._classify_email_safe(email)
                return self._to_opportunity_item(email, classification)

        results = await asyncio.gather(
            *[classify_one(email) for email in candidates],
            return_exceptions=True,
        )

        opportunities: list[OpportunityItem] = []
        for email, result in zip(candidates, results, strict=True):
            if isinstance(result, Exception):
                logger.warning(
                    "opportunity_email_skipped",
                    subject=(email.subject or "")[:80],
                    error=str(result),
                )
                fallback = self._to_opportunity_item(email, DEFAULT_CLASSIFICATION)
                if fallback:
                    opportunities.append(fallback)
                continue
            if result is not None:
                opportunities.append(result)

        opportunities.sort(key=lambda item: -item.score)

        logger.info(
            "opportunity_detection_complete",
            user_id=str(user.id),
            analyzed=len(candidates),
            opportunities=len(opportunities),
        )
        return OpportunityResponse(opportunities=opportunities)

    @staticmethod
    def _filter_emails(
        emails: list[EmailMessage],
        user_email: str,
    ) -> list[EmailMessage]:
        filtered: list[EmailMessage] = []
        for email in emails:
            if set(email.labels) & EXCLUDED_LABELS:
                continue
            sender = (email.sender or "").lower()
            if user_email and user_email in sender:
                continue
            filtered.append(email)
        return filtered

    async def _classify_email_safe(self, email: EmailMessage) -> LLMSingleOpportunityResult:
        content = (email.snippet or email.body or "")[:MAX_CONTENT_CHARS]
        user_prompt = (
            f"From: {email.sender or 'Unknown'}\n"
            f"Subject: {email.subject or '(no subject)'}\n\n"
            f"{content}"
        )
        messages = [
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": user_prompt},
        ]

        try:
            raw_response = await self._groq.chat_completion(
                messages,
                temperature=0.0,
                json_mode=True,
                max_tokens=CLASSIFICATION_MAX_TOKENS,
            )
        except GroqRateLimitError as exc:
            logger.warning(
                "opportunity_groq_rate_limit",
                subject=(email.subject or "")[:80],
                error=exc.message,
            )
            return DEFAULT_CLASSIFICATION
        except LLMAnalysisError as exc:
            logger.warning(
                "opportunity_groq_request_failed",
                subject=(email.subject or "")[:80],
                error=str(exc),
            )
            return DEFAULT_CLASSIFICATION

        return self._parse_groq_response(raw_response)

    def _parse_groq_response(self, raw_response: str) -> LLMSingleOpportunityResult:
        cleaned = raw_response.strip()

        # Attempt 1: direct JSON parse
        try:
            parsed = json.loads(cleaned)
            return self._validate_classification(parsed)
        except (json.JSONDecodeError, ValueError):
            pass

        # Attempt 2: extract JSON from markdown code fence or embedded object
        json_candidates = re.findall(r"\{[\s\S]*?\}", cleaned)
        for candidate in reversed(json_candidates):
            try:
                parsed = json.loads(candidate)
                return self._validate_classification(parsed)
            except (json.JSONDecodeError, ValueError):
                continue

        # Attempt 3: regex field extraction
        logger.error(f"Raw Groq Response: {raw_response}")
        extracted = self._regex_extract_fields(cleaned)
        if extracted:
            try:
                return self._validate_classification(extracted)
            except ValueError:
                pass

        logger.warning("opportunity_using_default_classification")
        return DEFAULT_CLASSIFICATION

    @staticmethod
    def _validate_classification(data: dict) -> LLMSingleOpportunityResult:
        if "opportunities" in data and isinstance(data["opportunities"], list):
            if data["opportunities"]:
                data = data["opportunities"][0]

        result = LLMSingleOpportunityResult.model_validate(data)
        if result.opportunity_type not in VALID_OPPORTUNITY_TYPES:
            result = result.model_copy(
                update={"opportunity_type": OpportunityType.NETWORKING.value},
            )
        return result

    @staticmethod
    def _regex_extract_fields(text: str) -> dict | None:
        opportunity_type_match = re.search(
            r'"opportunity_type"\s*:\s*"([^"]+)"',
            text,
            re.IGNORECASE,
        )
        score_match = re.search(r'"score"\s*:\s*(\d+)', text, re.IGNORECASE)
        recommendation_match = re.search(
            r'"recommendation"\s*:\s*"([^"]+)"',
            text,
            re.IGNORECASE,
        )

        if not any([opportunity_type_match, score_match, recommendation_match]):
            return None

        return {
            "opportunity_type": (
                opportunity_type_match.group(1)
                if opportunity_type_match
                else DEFAULT_CLASSIFICATION.opportunity_type
            ),
            "score": int(score_match.group(1)) if score_match else DEFAULT_CLASSIFICATION.score,
            "recommendation": (
                recommendation_match.group(1)
                if recommendation_match
                else DEFAULT_CLASSIFICATION.recommendation
            ),
        }

    @staticmethod
    def _to_opportunity_item(
        email: EmailMessage,
        classification: LLMSingleOpportunityResult,
    ) -> OpportunityItem | None:
        is_opportunity = classification.is_opportunity
        if is_opportunity is False:
            return None
        if classification.score < MIN_OPPORTUNITY_SCORE:
            return None

        opportunity_type = classification.opportunity_type
        if opportunity_type not in VALID_OPPORTUNITY_TYPES:
            opportunity_type = OpportunityType.BUSINESS_OPPORTUNITY.value

        return OpportunityItem(
            subject=email.subject or "(no subject)",
            sender=email.sender or "Unknown",
            opportunity_type=opportunity_type,
            score=classification.score,
            recommendation=classification.recommendation,
        )
