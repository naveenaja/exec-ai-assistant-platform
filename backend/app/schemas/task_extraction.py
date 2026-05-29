"""Task extraction request/response schemas."""

from enum import Enum

from pydantic import BaseModel, Field


class TaskPriority(str, Enum):
    HIGH = "HIGH"
    MEDIUM = "MEDIUM"
    LOW = "LOW"


class ExtractedTask(BaseModel):
    task: str = Field(min_length=1, description="Actionable task extracted from the email")
    priority: TaskPriority = Field(description="Task urgency level")
    deadline: str | None = Field(
        default=None,
        description="Deadline if mentioned in the email (e.g. 'Friday', '2026-06-01')",
    )


class TaskExtractionRequest(BaseModel):
    subject: str = Field(min_length=1, max_length=500, description="Email subject line")
    sender: str = Field(min_length=1, max_length=255, description="Email sender address or name")
    body: str = Field(min_length=1, max_length=10000, description="Email body content")


class TaskExtractionResponse(BaseModel):
    success: bool = True
    message: str | None = None
    tasks: list[ExtractedTask] = Field(default_factory=list)


class LLMTaskExtractionResult(BaseModel):
    """Internal schema for validating Groq JSON output."""

    tasks: list[ExtractedTask] = Field(default_factory=list)
