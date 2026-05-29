"""Application-specific exceptions and HTTP error mapping."""


class AppException(Exception):
    """Base exception with HTTP status code and message."""

    def __init__(self, message: str, status_code: int = 400) -> None:
        self.message = message
        self.status_code = status_code
        super().__init__(message)


class DuplicateEmailError(AppException):
    def __init__(self, email: str) -> None:
        super().__init__(f"Email '{email}' is already registered", status_code=409)


class InvalidCredentialsError(AppException):
    def __init__(self) -> None:
        super().__init__("Invalid email or password", status_code=401)


class InactiveUserError(AppException):
    def __init__(self) -> None:
        super().__init__("User account is inactive", status_code=403)


class TokenValidationError(AppException):
    def __init__(self, detail: str = "Invalid or expired token") -> None:
        super().__init__(detail, status_code=401)


class UserNotFoundError(AppException):
    def __init__(self) -> None:
        super().__init__("User not found", status_code=404)


class TokenEncryptionError(AppException):
    def __init__(self, detail: str = "Token encryption error") -> None:
        super().__init__(detail, status_code=500)


class GoogleOAuthError(AppException):
    def __init__(self, detail: str = "Google OAuth authentication failed") -> None:
        super().__init__(detail, status_code=400)


class GoogleTokenNotFoundError(AppException):
    def __init__(self) -> None:
        super().__init__(
            "Gmail is not connected. Complete Google OAuth login first.",
            status_code=404,
        )


class GmailAPIError(AppException):
    def __init__(self, detail: str = "Gmail API request failed") -> None:
        super().__init__(detail, status_code=502)


class LLMAnalysisError(AppException):
    def __init__(self, detail: str = "AI analysis failed") -> None:
        super().__init__(detail, status_code=502)


class GroqRateLimitError(AppException):
    def __init__(
        self,
        detail: str = "Groq rate limit reached. Please retry after 20 seconds.",
    ) -> None:
        super().__init__(detail, status_code=429)

