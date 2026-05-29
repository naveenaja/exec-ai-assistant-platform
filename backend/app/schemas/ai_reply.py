"""AI reply generation request/response schemas."""

from typing import Literal

from pydantic import BaseModel, Field

ReplyTone = Literal["Professional", "Executive", "Technical", "Sales", "Investor"]


class GenerateReplyRequest(BaseModel):
    subject: str = Field(min_length=1, max_length=500)
    sender: str = Field(min_length=1, max_length=255)
    body: str = Field(min_length=1, max_length=10000)
    tone: ReplyTone = "Professional"


class GenerateReplyResponse(BaseModel):
    success: bool = True
    message: str
    tone: ReplyTone
    reply: str


class AutoReplyResponse(BaseModel):
    success: bool = True
    message: str | None = None
    email_id: str | None = None
    tone: str | None = None
    draft: str | None = None
