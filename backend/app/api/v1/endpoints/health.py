"""Health check endpoint with dependency probes."""

import time
from typing import Literal

from fastapi import APIRouter, status
from fastapi.responses import JSONResponse
from sqlalchemy import text

from app import __version__
from app.core.config import settings
from app.db.database import engine
from app.db.redis import get_redis
from app.schemas.health import HealthResponse, ServiceHealth

router = APIRouter(tags=["health"])


async def _check_postgres() -> ServiceHealth:
    start = time.perf_counter()
    try:
        async with engine.connect() as conn:
            await conn.execute(text("SELECT 1"))
        latency_ms = (time.perf_counter() - start) * 1000
        return ServiceHealth(status="healthy", latency_ms=round(latency_ms, 2))
    except Exception as exc:
        return ServiceHealth(status="unhealthy", detail=str(exc))


async def _check_redis() -> ServiceHealth:
    start = time.perf_counter()
    try:
        redis = get_redis()
        await redis.ping()
        latency_ms = (time.perf_counter() - start) * 1000
        return ServiceHealth(status="healthy", latency_ms=round(latency_ms, 2))
    except Exception as exc:
        return ServiceHealth(status="unhealthy", detail=str(exc))


def _aggregate_status(
    services: dict[str, ServiceHealth],
) -> Literal["healthy", "unhealthy", "degraded"]:
    statuses = {service.status for service in services.values()}
    if statuses == {"healthy"}:
        return "healthy"
    if "healthy" in statuses:
        return "degraded"
    return "unhealthy"


@router.get(
    "/health",
    response_model=HealthResponse,
    summary="Health check",
    description="Returns application and dependency health status.",
)
async def health_check() -> JSONResponse:
    services = {
        "postgres": await _check_postgres(),
        "redis": await _check_redis(),
    }
    overall = _aggregate_status(services)

    payload = HealthResponse(
        status=overall,
        app_name=settings.app_name,
        version=__version__,
        environment=settings.app_env,
        services=services,
    )

    http_status = (
        status.HTTP_200_OK
        if overall in ("healthy", "degraded")
        else status.HTTP_503_SERVICE_UNAVAILABLE
    )
    return JSONResponse(status_code=http_status, content=payload.model_dump(mode="json"))


@router.get(
    "/health/live",
    summary="Liveness probe",
    description="Lightweight probe for orchestrators (no dependency checks).",
)
async def liveness() -> dict[str, str]:
    return {"status": "alive"}


@router.get(
    "/health/ready",
    summary="Readiness probe",
    description="Readiness probe that verifies critical dependencies.",
)
async def readiness() -> JSONResponse:
    postgres = await _check_postgres()
    if postgres.status != "healthy":
        return JSONResponse(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            content={"status": "not_ready", "postgres": postgres.model_dump()},
        )
    return JSONResponse(content={"status": "ready"})
