
import json

from flask import current_app
from redis import Redis
from redis.exceptions import RedisError


def init_cache(app):
    """Initialize Redis client for Flask API caching."""

    app.extensions["redis_cache"] = Redis.from_url(
        app.config["CACHE_REDIS_URL"],
        decode_responses=True,
        socket_connect_timeout=1,
        socket_timeout=1
    )


def get_cached_json(key):
    """Get JSON data from Redis."""

    try:
        redis_client = current_app.extensions["redis_cache"]

        cached_data = redis_client.get(key)

        if cached_data is None:
            return None

        return json.loads(cached_data)

    except (RedisError, ValueError, TypeError):
        current_app.logger.warning(
            "Redis cache read failed for key: %s",
            key
        )
        return None


def set_cached_json(key, data, timeout):
    """Store JSON data in Redis with expiry."""

    try:
        redis_client = current_app.extensions["redis_cache"]

        redis_client.setex(
            key,
            timeout,
            json.dumps(data)
        )

        return True

    except (RedisError, ValueError, TypeError):
        current_app.logger.warning(
            "Redis cache write failed for key: %s",
            key
        )
        return False


def delete_cached_key(key):
    """Delete one cache entry."""

    try:
        redis_client = current_app.extensions["redis_cache"]
        redis_client.delete(key)

        return True

    except RedisError:
        current_app.logger.warning(
            "Redis cache deletion failed for key: %s",
            key
        )
        return False






def delete_cached_pattern(pattern):


    try:
        redis_client = current_app.extensions["redis_cache"]

        keys = list(redis_client.scan_iter(match=pattern))

        if keys:
            redis_client.delete(*keys)

        return len(keys)
    

    except RedisError:
        current_app.logger.warning(
            "Redis cache pattern deletion failed: %s", pattern
        )
        return 0