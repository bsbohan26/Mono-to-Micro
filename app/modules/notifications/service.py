"""Notification business logic.

EXTRACTED. This module used to import the Orders and Users repositories directly
and was called in-process during order creation. It is now event-driven: it
receives an `order.created` payload (from the shared Redis event channel) and no
longer depends on the orders or users modules at import time. That severed
dependency is what lets notifications deploy and scale on its own.

It still uses the shared session (via NotificationRepository) to persist a
record and the shared Redis client for the `notif:sent:{order_id}` dedup key.
"""

import logging

from sqlalchemy.orm import Session

from app.core.cache import redis_client
from app.modules.notifications.models import Notification
from app.modules.notifications.repository import NotificationRepository

logger = logging.getLogger(__name__)

# Redis dedup key prefix: prevents sending the same order notification twice.
DEDUP_PREFIX = "notif:sent:"
DEDUP_TTL_SECONDS = 86400


class NotificationService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.repo = NotificationRepository(session)

    def handle_order_created(self, event: dict) -> Notification | None:
        """Process one `order.created` event. Idempotent via the Redis dedup key.

        The event payload carries the fields needed to render the message, so
        this service does not read the orders or users tables.
        """
        order_id = event["order_id"]
        dedup_key = f"{DEDUP_PREFIX}{order_id}"
        if redis_client.get(dedup_key):
            logger.info("Skipping duplicate notification for order_id=%s", order_id)
            return None

        message = (
            f"Hi {event['user_name']}, your order #{order_id} "
            f"for {event['item']} was received."
        )
        notification = self.repo.create(
            order_id=order_id,
            user_id=event["user_id"],
            channel="email",
            message=message,
        )

        # Mark as sent so repeated events for the same order are ignored.
        redis_client.set(dedup_key, "1", ex=DEDUP_TTL_SECONDS)
        logger.info(
            "Sent notification id=%s for order_id=%s to user_id=%s",
            notification.id,
            order_id,
            event["user_id"],
        )
        return notification

    def list_for_order(self, order_id: int) -> list[Notification]:
        return self.repo.list_for_order(order_id)
