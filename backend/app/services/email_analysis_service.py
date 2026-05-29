"""Email analysis orchestration — Gmail fetch + Groq LLM understanding."""

import asyncio
from datetime import datetime, timezone

from app.agents.message_understanding import MessageUnderstandingAgent
from app.core.logging import get_logger
from app.models.user import User
from app.schemas.email_analysis import EmailAIAnalysis, EmailAnalysisListResponse
from app.schemas.gmail import EmailMessage
from app.services.gmail_service import GmailService

logger = get_logger(__name__)

MAX_CONCURRENT_ANALYSES = 5


class EmailAnalysisService:
    def __init__(
        self,
        gmail_service: GmailService,
        agent: MessageUnderstandingAgent | None = None,
    ) -> None:
        self._gmail_service = gmail_service
        self._agent = agent or MessageUnderstandingAgent()

    async def analyze_latest_emails(
        self,
        user: User,
        limit: int = 10,
    ) -> EmailAnalysisListResponse:
        email_list = await self._gmail_service.fetch_latest_emails(user, limit=limit)
        semaphore = asyncio.Semaphore(MAX_CONCURRENT_ANALYSES)

        async def analyze_one(email: EmailMessage) -> EmailAIAnalysis:
            async with semaphore:
                result = await self._agent.analyze_email(email)
                return EmailAIAnalysis(
                    email=email,
                    category=result.category,
                    priority=result.priority,
                    action_required=result.action_required,
                    follow_up_needed=result.follow_up_needed,
                    ai_summary=result.ai_summary,
                )

        analyses = await asyncio.gather(
            *[analyze_one(email) for email in email_list.emails],
        )

        logger.info(
            "email_ai_analysis_complete",
            user_id=str(user.id),
            count=len(analyses),
        )

        return EmailAnalysisListResponse(
            message=f"Analyzed {len(analyses)} emails with AI",
            count=len(analyses),
            analyzed_at=datetime.now(timezone.utc),
            analyses=list(analyses),
        )
