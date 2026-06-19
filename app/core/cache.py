"""Shared Redis client.

A single module-level client built from REDIS_URL, imported wherever caching or
key-based coordination is needed (orders user-lookup cache, notifications dedup
keys). The extracted notifications service should reuse this exact pattern.
"""

import redis

from app.core.config import settings

# Module-level singleton. `decode_responses=True` so callers get str, not bytes.
redis_client = redis.from_url(settings.REDIS_URL, decode_responses=True)
