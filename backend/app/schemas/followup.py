"""Smart follow-up detection schemas."""

from pydantic import BaseModel, Field


class FollowUpItem(BaseModel):
    subject: str = Field(description="Email subject line")
    sender: str = Field(description="Email sender")
    priority: str = Field(description="Follow-up priority: HIGH, MEDIUM, or LOW")
    days_pending: int = Field(ge=0, description="Approximate days since the email was received")
    recommendation: str = Field(description="AI recommendation for follow-up action")


class FollowUpResponse(BaseModel):
    success: bool = True
    message: str | None = None
    follow_ups: list[FollowUpItem] = Field(default_factory=list)


class LLMFollowUpClassification(BaseModel):
    index: int
    needs_follow_up: bool
    priority: str
    recommendation: str


class LLMFollowUpBatchResult(BaseModel):
    results: list[LLMFollowUpClassification] = Field(default_factory=list)
