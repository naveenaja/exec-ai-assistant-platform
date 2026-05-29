"""Google OAuth and Gmail API endpoints."""

from typing import Annotated

from fastapi import APIRouter, Depends, Query
from fastapi.responses import RedirectResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import GroqRateLimitError
from app.core.dependencies import get_current_active_user
from app.db.database import get_db
from app.integrations.google.oauth import verify_oauth_state
from app.models.user import User
from app.schemas.ai_reply import AutoReplyResponse, GenerateReplyRequest, GenerateReplyResponse, ReplyTone
from app.schemas.email_analysis import EmailAnalysisListResponse
from app.schemas.executive_summary import ExecutiveSummaryResponse
from app.schemas.followup import FollowUpResponse
from app.schemas.opportunity import OpportunityResponse
from app.schemas.relationship import RelationshipResponse
from app.schemas.task_extraction import TaskExtractionRequest, TaskExtractionResponse
from app.schemas.gmail import (
    EmailListResponse,
    GoogleCallbackResponse,
    GoogleConnectionStatus,
    GoogleLoginResponse,
)
from app.services.ai_reply_service import AIReplyService
from app.services.email_analysis_service import EmailAnalysisService
from app.services.gmail_service import GmailService
from app.services.executive_summary_service import ExecutiveSummaryService
from app.services.followup_service import FollowUpService
from app.services.opportunity_service import OpportunityService
from app.services.relationship_service import RelationshipService
from app.services.task_extraction_service import TaskExtractionService

router = APIRouter(prefix="/google", tags=["google"])


def get_gmail_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> GmailService:
    return GmailService(db)


def get_email_analysis_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> EmailAnalysisService:
    return EmailAnalysisService(GmailService(db))


def get_ai_reply_service() -> AIReplyService:
    return AIReplyService()


def get_task_extraction_service() -> TaskExtractionService:
    return TaskExtractionService()


def get_executive_summary_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> ExecutiveSummaryService:
    gmail_service = GmailService(db)
    return ExecutiveSummaryService(
        gmail_service=gmail_service,
        email_analysis_service=EmailAnalysisService(gmail_service),
        task_extraction_service=TaskExtractionService(),
    )


def get_followup_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> FollowUpService:
    return FollowUpService(GmailService(db))


def get_relationship_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> RelationshipService:
    return RelationshipService(GmailService(db))


def get_opportunity_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> OpportunityService:
    return OpportunityService(GmailService(db))


@router.get(
    "/login",
    response_model=GoogleLoginResponse,
    summary="Start Google OAuth login",
    description="Returns the Google authorization URL. Requires platform JWT authentication.",
)
async def google_login(
    current_user: Annotated[User, Depends(get_current_active_user)],
    gmail_service: Annotated[GmailService, Depends(get_gmail_service)],
) -> GoogleLoginResponse:
    return await gmail_service.get_login_url(current_user)


@router.get(
    "/callback",
    summary="Google OAuth callback",
    description="Handles Google's redirect, stores encrypted tokens, and completes Gmail connection.",
    response_model=None # type: ignore 
)
async def google_callback(
    code: Annotated[str, Query(description="Authorization code from Google")],
    state: Annotated[str, Query(description="Signed OAuth state token")],
    gmail_service: Annotated[GmailService, Depends(get_gmail_service)],
) -> RedirectResponse: 
    user_id = verify_oauth_state(state)
    result = await gmail_service.handle_oauth_callback(code, user_id)

    if settings.google_oauth_success_redirect:
        base = settings.google_oauth_success_redirect.split("?")[0]
        redirect_url = f"{base}?gmail=connected&email={result.google_email}"
        return RedirectResponse(url=redirect_url, status_code=302)

    return result


@router.get(
    "/status",
    response_model=GoogleConnectionStatus,
    summary="Gmail connection status",
)
async def gmail_connection_status(
    current_user: Annotated[User, Depends(get_current_active_user)],
    gmail_service: Annotated[GmailService, Depends(get_gmail_service)],
) -> GoogleConnectionStatus:
    return await gmail_service.get_connection_status(current_user)


@router.delete(
    "/disconnect",
    summary="Disconnect Gmail account",
    status_code=204,
)
async def disconnect_gmail(
    current_user: Annotated[User, Depends(get_current_active_user)],
    gmail_service: Annotated[GmailService, Depends(get_gmail_service)],
) -> None:
    await gmail_service.disconnect_gmail(current_user)


@router.get(
    "/gmail/emails",
    response_model=EmailListResponse,
    summary="Fetch latest Gmail messages",
    description="Returns the latest 10 emails from the authenticated user's connected Gmail account.",
)
async def fetch_latest_emails(
    current_user: Annotated[User, Depends(get_current_active_user)],
    gmail_service: Annotated[GmailService, Depends(get_gmail_service)],
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
) -> EmailListResponse:
    return await gmail_service.fetch_latest_emails(current_user, limit=limit)


@router.get(
    "/gmail/ai-analysis",
    response_model=EmailAnalysisListResponse,
    summary="AI analysis of latest Gmail messages",
    description=(
        "Fetches the latest Gmail messages and analyzes each with Groq LLM. "
        "Returns category, priority, action flags, and executive summary per email."
    ),
)
async def analyze_gmail_with_ai(
    current_user: Annotated[User, Depends(get_current_active_user)],
    analysis_service: Annotated[EmailAnalysisService, Depends(get_email_analysis_service)],
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
) -> EmailAnalysisListResponse:
    return await analysis_service.analyze_latest_emails(current_user, limit=limit)


@router.post(
    "/gmail/generate-reply",
    response_model=GenerateReplyResponse,
    summary="Generate AI email reply draft",
    description=(
        "Generates an executive-level email reply draft using Groq LLM. "
        "Supports Professional, Executive, Technical, Sales, and Investor tones."
    ),
)
async def generate_email_reply(
    payload: GenerateReplyRequest,
    _current_user: Annotated[User, Depends(get_current_active_user)],
    reply_service: Annotated[AIReplyService, Depends(get_ai_reply_service)],
) -> GenerateReplyResponse:
    reply = await reply_service.generate_reply(
        subject=payload.subject,
        sender=payload.sender,
        body=payload.body,
        tone=payload.tone,
    )
    return GenerateReplyResponse(
        message="Reply draft generated successfully",
        tone=payload.tone,
        reply=reply,
    )


@router.get(
    "/gmail/auto-reply",
    response_model=AutoReplyResponse,
    summary="Generate AI reply draft for a Gmail message",
    description=(
        "Fetches a Gmail message by ID and generates an AI reply draft. "
        "Requires JWT authentication and a connected Gmail account."
    ),
)
async def auto_reply_to_email(
    current_user: Annotated[User, Depends(get_current_active_user)],
    gmail_service: Annotated[GmailService, Depends(get_gmail_service)],
    reply_service: Annotated[AIReplyService, Depends(get_ai_reply_service)],
    email_id: Annotated[str, Query(min_length=1, description="Gmail message ID")],
    tone: Annotated[ReplyTone, Query(description="Reply tone")] = "Professional",
) -> AutoReplyResponse:
    email = await gmail_service.fetch_email_by_id(current_user, email_id)
    body = email.body or email.snippet or ""
    try:
        draft = await reply_service.generate_reply(
            subject=email.subject or "(no subject)",
            sender=email.sender or "Unknown",
            body=body,
            tone=tone,
        )
    except GroqRateLimitError as exc:
        return AutoReplyResponse(
            success=False,
            message=exc.message,
        )
    return AutoReplyResponse(
        email_id=email_id,
        tone=tone,
        draft=draft,
    )


@router.post(
    "/gmail/extract-tasks",
    response_model=TaskExtractionResponse,
    summary="Extract actionable tasks from email content",
    description=(
        "Analyzes email subject, sender, and body using Groq LLM to extract "
        "actionable tasks with priority and deadline. Requires JWT authentication."
    ),
)
async def extract_tasks_from_email(
    payload: TaskExtractionRequest,
    _current_user: Annotated[User, Depends(get_current_active_user)],
    task_service: Annotated[TaskExtractionService, Depends(get_task_extraction_service)],
) -> TaskExtractionResponse:
    try:
        return await task_service.extract_tasks(payload)
    except GroqRateLimitError as exc:
        return TaskExtractionResponse(
            success=False,
            message=exc.message,
            tasks=[],
        )


@router.get(
    "/gmail/executive-summary",
    response_model=ExecutiveSummaryResponse,
    summary="Executive daily email summary",
    description=(
        "Fetches the latest 10 Gmail messages, runs AI analysis and task extraction, "
        "and returns an aggregated executive dashboard with priority counts, pending tasks, "
        "key opportunities, and an AI-generated brief. Requires JWT authentication."
    ),
)
async def get_executive_summary(
    current_user: Annotated[User, Depends(get_current_active_user)],
    summary_service: Annotated[
        ExecutiveSummaryService,
        Depends(get_executive_summary_service),
    ],
) -> ExecutiveSummaryResponse:
    try:
        return await summary_service.generate_executive_summary(current_user, limit=10)
    except GroqRateLimitError as exc:
        return ExecutiveSummaryResponse(
            success=False,
            message=exc.message,
        )


@router.get(
    "/gmail/followups",
    response_model=FollowUpResponse,
    summary="Detect emails requiring follow-up",
    description=(
        "Fetches the latest Gmail messages, identifies unread or unanswered conversations, "
        "calculates days pending, and uses Groq AI to classify follow-up necessity. "
        "Requires JWT authentication and a connected Gmail account."
    ),
)
async def detect_email_followups(
    current_user: Annotated[User, Depends(get_current_active_user)],
    followup_service: Annotated[FollowUpService, Depends(get_followup_service)],
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
) -> FollowUpResponse:
    try:
        return await followup_service.detect_followups(current_user, limit=limit)
    except GroqRateLimitError as exc:
        return FollowUpResponse(
            success=False,
            message=exc.message,
            follow_ups=[],
        )


@router.get(
    "/gmail/relationships",
    response_model=RelationshipResponse,
    summary="Analyze contact relationships from Gmail",
    description=(
        "Fetches recent Gmail messages, groups them by sender, calculates communication "
        "frequency, and uses Groq AI to classify relationship type and importance score. "
        "Requires JWT authentication and a connected Gmail account."
    ),
)
async def analyze_contact_relationships(
    current_user: Annotated[User, Depends(get_current_active_user)],
    relationship_service: Annotated[
        RelationshipService,
        Depends(get_relationship_service),
    ],
    limit: Annotated[int, Query(ge=1, le=50)] = 20,
) -> RelationshipResponse:
    try:
        return await relationship_service.analyze_relationships(current_user, limit=limit)
    except GroqRateLimitError as exc:
        return RelationshipResponse(
            success=False,
            message=exc.message,
            contacts=[],
        )


@router.get(
    "/gmail/opportunities",
    response_model=OpportunityResponse,
    summary="Detect business opportunities in Gmail",
    description=(
        "Fetches recent Gmail messages and uses Groq AI to detect business opportunities "
        "such as client deals, investor discussions, partnerships, and recruitment. "
        "Returns opportunity type, score, and executive recommendation. "
        "Requires JWT authentication and a connected Gmail account."
    ),
)
async def detect_business_opportunities(
    current_user: Annotated[User, Depends(get_current_active_user)],
    opportunity_service: Annotated[
        OpportunityService,
        Depends(get_opportunity_service),
    ],
    limit: Annotated[int, Query(ge=1, le=50)] = 10,
) -> OpportunityResponse:
    try:
        return await opportunity_service.detect_opportunities(current_user, limit=limit)
    except GroqRateLimitError as exc:
        return OpportunityResponse(
            success=False,
            message=exc.message,
            opportunities=[],
        )
