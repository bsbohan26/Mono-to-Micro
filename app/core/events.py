"""Shared, lightweight event channel over Redis.

Publishers push a JSON payload onto a per-event-type Redis list; consumers block
on it. This reuses the shared `redis_client` so the extracted notifications
service keeps the same infra conventions as the rest of the platform -- no new
datastore and no message broker, exactly as the PRD requires.

This is the seam that replaces the old in-process call from orders into
notifications.
"""

import json

from app.core.cache import redis_client

# Event type names. Keep these stable; they are the contract between producers
# (orders) and consumers (notifications).
ORDER_CREATED = "order.created"


def _key(event_type: str) -> str:
    return f"events:{event_type}"


def publish(event_type: str, payload: dict) -> None:
    """Publish an event. Non-blocking; returns once the event is enqueued."""
    redis_client.lpush(_key(event_type), json.dumps(payload))


def consume(event_type: str, timeout: int = 5) -> dict | None:
    """Block up to `timeout` seconds for the next event. None on timeout."""
    item = redis_client.brpop(_key(event_type), timeout=timeout)
    if item is None:
        return None
    _, raw = item
    return json.loads(raw)
