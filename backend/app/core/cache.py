from redis.asyncio import from_url as redis_from_url

from app.core.config import settings


def get_redis_client():
    return redis_from_url(settings.redis_url, encoding="utf-8", decode_responses=False)

