"""Redis client placeholder for caching, sessions, and pub/sub."""

from redis.asyncio import Redis

from app.core.config import settings
from app.core.logging import get_logger

logger = get_logger(__name__)

redis_client: Redis | None = None


async def init_redis() -> None:
    """Initialize the async Redis client on application startup."""
    global redis_client
    redis_client = Redis.from_url(
        settings.redis_connection_url,
        encoding="utf-8",
        decode_responses=True,
    )
    await redis_client.ping()
    logger.info("redis_connection_established", url=settings.redis_connection_url)


async def close_redis() -> None:
    """Close the Redis connection pool on shutdown."""
    global redis_client
    if redis_client is not None:
        await redis_client.aclose()
        redis_client = None
        logger.info("redis_connection_closed")


def get_redis() -> Redis:
    """Return the active Redis client; raises if not initialized."""
    if redis_client is None:
        raise RuntimeError("Redis client is not initialized")
    return redis_client
