"""Gmail and Google OAuth response schemas."""

from datetime import datetime

from pydantic import BaseModel, EmailStr, Field


class GoogleLoginResponse(BaseModel):
    authorization_url: str
    state: str


class GoogleCallbackResponse(BaseModel):
    success: bool = True
    message: str
    google_email: EmailStr
    connected_at: datetime


class GoogleConnectionStatus(BaseModel):
    connected: bool
    google_email: EmailStr | None = None
    token_expiry: datetime | None = None
    connected_at: datetime | None = None


class EmailMessage(BaseModel):
    id: str
    thread_id: str
    subject: str | None = None
    sender: str | None = None
    snippet: str | None = None
    body: str | None = None
    received_at: datetime | None = None
    labels: list[str] = Field(default_factory=list)


class EmailListResponse(BaseModel):
    success: bool = True
    message: str
    count: int
    emails: list[EmailMessage]
