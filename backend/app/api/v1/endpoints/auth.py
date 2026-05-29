"""Authentication endpoints: register, login, and protected routes."""

from typing import Annotated

from fastapi import APIRouter, Depends, status

from app.core.dependencies import get_auth_service, get_current_active_user
from app.models.user import User
from app.schemas.auth import (
    ApiResponse,
    UserLogin,
    UserRegister,
    UserResponse,
)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post(
    "/register",
    response_model=ApiResponse,
    status_code=status.HTTP_201_CREATED,
    summary="Register a new user",
)
async def register(
    payload: UserRegister,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> ApiResponse:
    user = await auth_service.register(payload)
    return ApiResponse(
        success=True,
        message="User registered successfully",
        data=user,
    )


@router.post(
    "/login",
    response_model=ApiResponse,
    summary="Login with email and password",
)
async def login(
    payload: UserLogin,
    auth_service: Annotated[AuthService, Depends(get_auth_service)],
) -> ApiResponse:
    result = await auth_service.login(payload.email, payload.password)
    return ApiResponse(
        success=True,
        message="Login successful",
        data=result,
    )


@router.get(
    "/me",
    response_model=ApiResponse,
    summary="Get current authenticated user (protected)",
)
async def get_me(
    current_user: Annotated[User, Depends(get_current_active_user)],
) -> ApiResponse:
    """Protected route example — requires a valid Bearer access token."""
    return ApiResponse(
        success=True,
        message="Authenticated user profile",
        data=UserResponse.model_validate(current_user),
    )
