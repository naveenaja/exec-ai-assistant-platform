"""Shared FastAPI dependencies — re-exported from core."""

from app.core.dependencies import (
    bearer_scheme,
    get_auth_service,
    get_current_active_user,
    get_current_user,
    get_token_payload,
)

__all__ = [
    "bearer_scheme",
    "get_auth_service",
    "get_current_active_user",
    "get_current_user",
    "get_token_payload",
]
