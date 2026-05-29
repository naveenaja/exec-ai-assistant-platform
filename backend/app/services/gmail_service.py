"""Gmail integration service — token persistence and email retrieval."""

from datetime import datetime, timedelta, timezone
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.exceptions import GoogleOAuthError, GoogleTokenNotFoundError
from app.core.token_encryption import decrypt_token, encrypt_token
from app.integrations.google.gmail_client import GmailAPIClient
from app.integrations.google.oauth import (
    build_authorization_url,
    create_oauth_state,
    exchange_code_for_tokens,
    fetch_google_user_email,
    refresh_access_token,
)
from app.models.google_token import GoogleToken
from app.models.user import User
from app.schemas.gmail import (
    EmailListResponse,
    EmailMessage,
    GoogleCallbackResponse,
    GoogleConnectionStatus,
    GoogleLoginResponse,
)


class GmailService:
    def __init__(self, db: AsyncSession) -> None:
        self.db = db

    async def get_login_url(self, user: User) -> GoogleLoginResponse:
        state = create_oauth_state(user.id)
        authorization_url = build_authorization_url(state)
        return GoogleLoginResponse(authorization_url=authorization_url, state=state)

    async def handle_oauth_callback(self, code: str, user_id: UUID) -> GoogleCallbackResponse:
        token_data = await exchange_code_for_tokens(code)
        access_token = str(token_data["access_token"])
        refresh_token = token_data.get("refresh_token")
        expires_in = int(token_data.get("expires_in", 3600))
        google_email = await fetch_google_user_email(access_token)

        token_expiry = datetime.now(timezone.utc) + timedelta(seconds=expires_in)
        scopes = " ".join(settings.google_gmail_scopes)

        existing = await self._get_token_record(user_id)
        if existing is None:
            record = GoogleToken(
                user_id=user_id,
                google_email=google_email,
                access_token_encrypted=encrypt_token(access_token),
                refresh_token_encrypted=encrypt_token(refresh_token) if refresh_token else None,
                token_expiry=token_expiry,
                scopes=scopes,
            )
            self.db.add(record)
            await self.db.flush()
            await self.db.refresh(record)
            connected_at = record.created_at
        else:
            existing.google_email = google_email
            existing.access_token_encrypted = encrypt_token(access_token)
            if refresh_token:
                existing.refresh_token_encrypted = encrypt_token(refresh_token)
            existing.token_expiry = token_expiry
            existing.scopes = scopes
            await self.db.flush()
            await self.db.refresh(existing)
            connected_at = existing.updated_at

        return GoogleCallbackResponse(
            message="Gmail connected successfully",
            google_email=google_email,
            connected_at=connected_at,
        )

    async def get_connection_status(self, user: User) -> GoogleConnectionStatus:
        record = await self._get_token_record(user.id)
        if record is None:
            return GoogleConnectionStatus(connected=False)
        return GoogleConnectionStatus(
            connected=True,
            google_email=record.google_email,
            token_expiry=record.token_expiry,
            connected_at=record.created_at,
        )

    async def disconnect_gmail(self, user: User) -> None:
        record = await self._get_token_record(user.id)
        if record is not None:
            await self.db.delete(record)
            await self.db.flush()

    async def fetch_latest_emails(self, user: User, limit: int = 10) -> EmailListResponse:
        access_token = await self._get_valid_access_token(user.id)
        client = GmailAPIClient(access_token)
        emails: list[EmailMessage] = await client.fetch_latest_emails(limit=limit)
        return EmailListResponse(
            message=f"Fetched {len(emails)} latest emails",
            count=len(emails),
            emails=emails,
        )

    async def fetch_email_by_id(self, user: User, email_id: str) -> EmailMessage:
        """Fetch a single email by Gmail message ID. Raises if Gmail is not connected."""
        access_token = await self._get_valid_access_token(user.id)
        client = GmailAPIClient(access_token)
        return await client.get_message_with_body(email_id)

    async def _get_token_record(self, user_id: UUID) -> GoogleToken | None:
        result = await self.db.execute(
            select(GoogleToken).where(GoogleToken.user_id == user_id),
        )
        return result.scalar_one_or_none()

    async def _get_valid_access_token(self, user_id: UUID) -> str:
        record = await self._get_token_record(user_id)
        if record is None:
            raise GoogleTokenNotFoundError()

        if record.token_expiry > datetime.now(timezone.utc) + timedelta(seconds=60):
            return decrypt_token(record.access_token_encrypted)

        if not record.refresh_token_encrypted:
            raise GoogleOAuthError("Google access token expired and no refresh token is available")

        refresh_token = decrypt_token(record.refresh_token_encrypted)
        refreshed = await refresh_access_token(refresh_token)

        access_token = str(refreshed["access_token"])
        expires_in = int(refreshed.get("expires_in", 3600))
        record.access_token_encrypted = encrypt_token(access_token)
        record.token_expiry = datetime.now(timezone.utc) + timedelta(seconds=expires_in)
        await self.db.flush()
        return access_token
