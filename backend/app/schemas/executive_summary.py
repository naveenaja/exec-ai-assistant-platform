"""Executive daily summary schemas."""

from pydantic import BaseModel, Field

from app.schemas.task_extraction import ExtractedTask


class KeyOpportunity(BaseModel):
    category: str = Field(description="Email category (e.g. Investor, Client, Partnership)")
    subject: str | None = Field(default=None, description="Source email subject")
    sender: str | None = Field(default=None, description="Source email sender")
    summary: str = Field(description="Brief opportunity summary")
    priority: str = Field(description="Priority level: HIGH, MEDIUM, or LOW")


class ExecutiveSummaryData(BaseModel):
    high_priority_emails: int = Field(description="Count of HIGH priority emails")
    medium_priority_emails: int = Field(description="Count of MEDIUM priority emails")
    low_priority_emails: int = Field(description="Count of LOW priority emails")
    pending_tasks: list[ExtractedTask] = Field(
        default_factory=list,
        description="Actionable tasks extracted from emails",
    )
    key_opportunities: list[KeyOpportunity] = Field(
        default_factory=list,
        description="Notable business opportunities from recent emails",
    )
    executive_brief: str = Field(description="AI-generated executive daily brief")


class ExecutiveSummaryResponse(BaseModel):
    success: bool = True
    message: str | None = None
    executive_summary: ExecutiveSummaryData | None = None
