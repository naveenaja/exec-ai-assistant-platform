"""Email AI analysis schemas."""

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field

from app.schemas.gmail import EmailMessage


class EmailCategory(str, Enum):
    RECRUITMENT = "Recruitment"
    INVESTOR = "Investor"
    CLIENT = "Client"
    INTERNAL = "Internal"
    PARTNERSHIP = "Partnership"
    GOVERNMENT = "Government"
    PERSONAL = "Personal"
    SPAM = "Spam"


class EmailPriority(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class EmailAnalysisResult(BaseModel):
    category: EmailCategory
    priority: EmailPriority
    action_required: bool
    follow_up_needed: bool
    ai_summary: str = Field(min_length=1, max_length=1000)


class EmailAIAnalysis(BaseModel):
    email: EmailMessage
    category: EmailCategory
    priority: EmailPriority
    action_required: bool
    follow_up_needed: bool
    ai_summary: str


class EmailAnalysisListResponse(BaseModel):
    success: bool = True
    message: str
    count: int
    analyzed_at: datetime
    analyses: list[EmailAIAnalysis]
