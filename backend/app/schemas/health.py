"""Health check response schemas."""

from datetime import datetime, timezone
from typing import Literal

from pydantic import BaseModel, Field


class ServiceHealth(BaseModel):
    status: Literal["healthy", "unhealthy", "degraded"]
    latency_ms: float | None = None
    detail: str | None = None


class HealthResponse(BaseModel):
    status: Literal["healthy", "unhealthy", "degraded"]
    app_name: str
    version: str
    environment: str
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    services: dict[str, ServiceHealth]
