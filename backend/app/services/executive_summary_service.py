"""Executive daily summary orchestration service."""

import asyncio
import json

from app.core.exceptions import LLMAnalysisError
from app.core.logging import get_logger
from app.integrations.groq.client import GroqClient
from app.models.user import User
from app.schemas.email_analysis import EmailAIAnalysis, EmailCategory, EmailPriority
from app.schemas.executive_summary import (
    ExecutiveSummaryData,
    ExecutiveSummaryResponse,
    KeyOpportunity,
)
from app.schemas.task_extraction import ExtractedTask, TaskExtractionRequest
from app.services.email_analysis_service import EmailAnalysisService
from app.services.gmail_service import GmailService
from app.services.task_extraction_service import TaskExtractionService

logger = get_logger(__name__)

OPPORTUNITY_CATEGORIES = {
    EmailCategory.INVESTOR,
    EmailCategory.CLIENT,
    EmailCategory.PARTNERSHIP,
}
MAX_CONCURRENT_TASK_EXTRACTIONS = 5
BRIEF_MAX_TOKENS = 400

BRIEF_SYSTEM_PROMPT = (
    "You are an executive chief of staff. Write a concise daily brief (3-5 sentences) "
    "for a C-level executive based on their email dashboard. "
    "Highlight urgent items, key decisions, and top opportunities. "
    "Use plain text only — no markdown or bullet points."
)


class ExecutiveSummaryService:
    """Aggregates Gmail, email analysis, and task extraction into an executive summary."""

    def __init__(
        self,
        gmail_service: GmailService,
        email_analysis_service: EmailAnalysisService,
        task_extraction_service: TaskExtractionService,
        groq_client: GroqClient | None = None,
    ) -> None:
        self._gmail_service = gmail_service
        self._email_analysis_service = email_analysis_service
        self._task_extraction_service = task_extraction_service
        self._groq = groq_client or GroqClient()

    async def generate_executive_summary(
        self,
        user: User,
        limit: int = 10,
    ) -> ExecutiveSummaryResponse:
        logger.info("executive_summary_started", user_id=str(user.id), limit=limit)

        analysis_response = await self._email_analysis_service.analyze_latest_emails(
            user,
            limit=limit,
        )
        analyses = analysis_response.analyses

        priority_counts = self._count_priorities(analyses)
        key_opportunities = self._extract_opportunities(analyses)
        pending_tasks = await self._extract_pending_tasks(analyses)
        executive_brief = await self._generate_brief(
            priority_counts=priority_counts,
            analyses=analyses,
            pending_tasks=pending_tasks,
            key_opportunities=key_opportunities,
        )

        summary = ExecutiveSummaryData(
            high_priority_emails=priority_counts["HIGH"],
            medium_priority_emails=priority_counts["MEDIUM"],
            low_priority_emails=priority_counts["LOW"],
            pending_tasks=pending_tasks,
            key_opportunities=key_opportunities,
            executive_brief=executive_brief,
        )

        logger.info(
            "executive_summary_complete",
            user_id=str(user.id),
            high_priority=priority_counts["HIGH"],
            task_count=len(pending_tasks),
            opportunity_count=len(key_opportunities),
        )

        return ExecutiveSummaryResponse(executive_summary=summary)

    @staticmethod
    def _count_priorities(analyses: list[EmailAIAnalysis]) -> dict[str, int]:
        counts = {"HIGH": 0, "MEDIUM": 0, "LOW": 0}
        for analysis in analyses:
            counts[analysis.priority.value] += 1
        return counts

    @staticmethod
    def _extract_opportunities(analyses: list[EmailAIAnalysis]) -> list[KeyOpportunity]:
        opportunities: list[KeyOpportunity] = []
        for analysis in analyses:
            if analysis.category not in OPPORTUNITY_CATEGORIES:
                continue
            if analysis.priority == EmailPriority.LOW:
                continue
            opportunities.append(
                KeyOpportunity(
                    category=analysis.category.value,
                    subject=analysis.email.subject,
                    sender=analysis.email.sender,
                    summary=analysis.ai_summary,
                    priority=analysis.priority.value,
                ),
            )
        return opportunities

    async def _extract_pending_tasks(
        self,
        analyses: list[EmailAIAnalysis],
    ) -> list[ExtractedTask]:
        actionable = [
            analysis
            for analysis in analyses
            if analysis.action_required or analysis.follow_up_needed
        ]
        if not actionable:
            return []

        semaphore = asyncio.Semaphore(MAX_CONCURRENT_TASK_EXTRACTIONS)

        async def extract_for_email(analysis: EmailAIAnalysis) -> list[ExtractedTask]:
            async with semaphore:
                body = analysis.email.body or analysis.email.snippet or analysis.ai_summary
                request = TaskExtractionRequest(
                    subject=analysis.email.subject or "(no subject)",
                    sender=analysis.email.sender or "Unknown",
                    body=body,
                )
                response = await self._task_extraction_service.extract_tasks(request)
                return response.tasks

        results = await asyncio.gather(
            *[extract_for_email(analysis) for analysis in actionable],
            return_exceptions=True,
        )

        pending: list[ExtractedTask] = []
        for result in results:
            if isinstance(result, Exception):
                logger.warning("task_extraction_skipped", error=str(result))
                continue
            pending.extend(result)
        return pending

    async def _generate_brief(
        self,
        priority_counts: dict[str, int],
        analyses: list[EmailAIAnalysis],
        pending_tasks: list[ExtractedTask],
        key_opportunities: list[KeyOpportunity],
    ) -> str:
        dashboard_data = {
            "priority_counts": priority_counts,
            "total_emails": len(analyses),
            "action_required_count": sum(1 for a in analyses if a.action_required),
            "top_summaries": [a.ai_summary for a in analyses[:5]],
            "pending_tasks": [t.model_dump() for t in pending_tasks[:5]],
            "key_opportunities": [o.model_dump() for o in key_opportunities[:5]],
        }

        messages = [
            {"role": "system", "content": BRIEF_SYSTEM_PROMPT},
            {"role": "user", "content": json.dumps(dashboard_data)},
        ]

        brief = await self._groq.chat_completion(
            messages,
            temperature=0.3,
            json_mode=False,
            max_tokens=BRIEF_MAX_TOKENS,
        )

        if not brief.strip():
            raise LLMAnalysisError("Failed to generate executive brief")

        return brief.strip()
