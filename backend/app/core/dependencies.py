"""FastAPI dependency injection for authentication."""

from typing import Annotated
from uuid import UUID

from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.exceptions import TokenValidationError
from app.core.security import decode_token
from app.db.database import get_db
from app.models.user import User
from app.services.auth_service import AuthService

bearer_scheme = HTTPBearer(auto_error=False)


def get_auth_service(
    db: Annotated[AsyncSession, Depends(get_db)],
) -> AuthService:
    return AuthService(db)


async def get_token_payload(
    credentials: Annotated[
        HTTPAuthorizationCredentials | None,
        Depends(bearer_scheme),
    ],
) -> dict:
    """Validate JWT access token and return decoded payload."""
    if credentials is None:
        raise TokenValidationError("Not authenticated")

    try:
        payload = decode_token(credentials.credentials)
    except ValueError as exc:
        raise TokenValidationError(str(exc)) from exc

    if payload.get("type") != "access":
        raise TokenValidationError("Invalid token type")

    subject = payload.get("sub")
    if not subject:
        raise TokenValidationError("Token missing subject")

    return payload


async def get_current_user(
    payload: Annotated[dict, Depends(get_token_payload)],
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> User:
    """Load the authenticated user from the database."""
    try:
        user_id = UUID(payload["sub"])
    except (ValueError, TypeError) as exc:
        raise TokenValidationError("Invalid token subject") from exc

    return await auth_service.get_active_user(user_id)


async def get_current_active_user(
    current_user: Annotated[User, Depends(get_current_user)],
) -> User:
    """Alias dependency for routes requiring an active user."""
    return current_user
