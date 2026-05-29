"""Google OAuth2 utility functions."""

from datetime import datetime, timedelta, timezone
from typing import Any
from urllib.parse import urlencode
from uuid import UUID

import httpx
from jose import JWTError, jwt

from app.core.config import settings
from app.core.exceptions import GoogleOAuthError

GOOGLE_AUTH_URL = "https://accounts.google.com/o/oauth2/v2/auth"
GOOGLE_TOKEN_URL = "https://oauth2.googleapis.com/token"
GOOGLE_USERINFO_URL = "https://www.googleapis.com/oauth2/v2/userinfo"


def _validate_google_config() -> None:
    if not settings.google_client_id or not settings.google_client_secret:
        raise GoogleOAuthError("Google OAuth credentials are not configured")


def create_oauth_state(user_id: UUID) -> str:
    """Create a signed state token binding the OAuth flow to a platform user."""
    _validate_google_config()
    expire = datetime.now(timezone.utc) + timedelta(minutes=settings.google_oauth_state_expire_minutes)
    payload = {
        "sub": str(user_id),
        "exp": expire,
        "type": "google_oauth_state",
    }
    return jwt.encode(payload, settings.secret_key, algorithm=settings.jwt_algorithm)


def verify_oauth_state(state: str) -> UUID:
    """Validate OAuth state and return the associated user ID."""
    try:
        payload = jwt.decode(state, settings.secret_key, algorithms=[settings.jwt_algorithm])
    except JWTError as exc:
        raise GoogleOAuthError("Invalid or expired OAuth state") from exc

    if payload.get("type") != "google_oauth_state":
        raise GoogleOAuthError("Invalid OAuth state type")

    try:
        return UUID(str(payload["sub"]))
    except (KeyError, ValueError, TypeError) as exc:
        raise GoogleOAuthError("Malformed OAuth state payload") from exc


def build_authorization_url(state: str) -> str:
    """Build the Google OAuth2 authorization URL."""
    _validate_google_config()
    params = {
        "client_id": settings.google_client_id,
        "redirect_uri": settings.google_redirect_uri,
        "response_type": "code",
        "scope": settings.google_gmail_scopes,
        "access_type": "offline",
        "include_granted_scopes": "true",
        "prompt": "consent",
        "state": state,
    }
    return f"{GOOGLE_AUTH_URL}?{urlencode(params)}"


async def exchange_code_for_tokens(code: str) -> dict[str, Any]:
    """Exchange an authorization code for Google OAuth tokens."""
    _validate_google_config()
    payload = {
        "code": code,
        "client_id": settings.google_client_id,
        "client_secret": settings.google_client_secret,
        "redirect_uri": settings.google_redirect_uri,
        "grant_type": "authorization_code",
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(GOOGLE_TOKEN_URL, data=payload)

    if response.status_code >= 400:
        detail = response.text
        raise GoogleOAuthError(f"Token exchange failed: {detail}")

    data = response.json()
    if "access_token" not in data:
        raise GoogleOAuthError("Token response missing access_token")
    return data


async def refresh_access_token(refresh_token: str) -> dict[str, Any]:
    """Refresh an expired Google access token."""
    _validate_google_config()
    payload = {
        "client_id": settings.google_client_id,
        "client_secret": settings.google_client_secret,
        "refresh_token": refresh_token,
        "grant_type": "refresh_token",
    }

    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.post(GOOGLE_TOKEN_URL, data=payload)

    if response.status_code >= 400:
        raise GoogleOAuthError("Failed to refresh Google access token")

    data = response.json()
    if "access_token" not in data:
        raise GoogleOAuthError("Refresh response missing access_token")
    return data


async def fetch_google_user_email(access_token: str) -> str:
    """Fetch the authenticated Google account email address."""
    headers = {"Authorization": f"Bearer {access_token}"}
    async with httpx.AsyncClient(timeout=30.0) as client:
        response = await client.get(GOOGLE_USERINFO_URL, headers=headers)

    if response.status_code >= 400:
        raise GoogleOAuthError("Failed to fetch Google user profile")

    data = response.json()
    email = data.get("email")
    if not email:
        raise GoogleOAuthError("Google profile response missing email")
    return str(email)
