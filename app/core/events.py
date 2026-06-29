"""Shared Redis-backed event channel.

Publisher: publish(channel, payload)  → RPUSH onto a Redis list.
Consumer:  consume(channel)           → BLPOP, blocks until an event arrives.

Both sides import the same channel constant so the name is never duplicated.
"""

import json

from app.core.cache import redis_client

ORDER_CREATED_CHANNEL = "orders:created"


def publish(channel: str, payload: dict) -> None:
    """Append a JSON-encoded event to a Redis list."""
    redis_client.rpush(channel, json.dumps(payload))


def consume(channel: str, timeout: int = 0) -> dict | None:
    """Block until an event is available on channel, then return it decoded.

    Returns None only when timeout > 0 and no event arrived in time.
    """
    result = redis_client.blpop(channel, timeout=timeout)
    if result is None:
        return None
    _, raw = result
    return json.loads(raw)
