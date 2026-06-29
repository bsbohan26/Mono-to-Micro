"""Notification business logic — event-driven.

Receives an order.created event payload (order_id, user_id, item, user_name)
and has no direct imports from the Orders or Users modules.
"""

import logging

from sqlalchemy.orm import Session

from app.core.cache import redis_client
from app.modules.notifications.models import Notification
from app.modules.notifications.repository import NotificationRepository

logger = logging.getLogger(__name__)

DEDUP_PREFIX = "notif:sent:"
DEDUP_TTL_SECONDS = 86400


class NotificationService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.repo = NotificationRepository(session)

    def notify_order_created(self, payload: dict) -> Notification | None:
        """Record and send one notification for a newly created order.

        Idempotent via the Redis dedup key notif:sent:{order_id}.
        """
        order_id = payload["order_id"]
        dedup_key = f"{DEDUP_PREFIX}{order_id}"
        if redis_client.get(dedup_key):
            logger.info("Skipping duplicate notification for order_id=%s", order_id)
            return None

        message = (
            f"Hi {payload['user_name']}, your order #{order_id} "
            f"for {payload['item']} was received."
        )
        notification = self.repo.create(
            order_id=order_id,
            user_id=payload["user_id"],
            channel="email",
            message=message,
        )

        redis_client.set(dedup_key, "1", ex=DEDUP_TTL_SECONDS)
        logger.info(
            "Sent notification id=%s for order_id=%s to user_id=%s",
            notification.id,
            order_id,
            payload["user_id"],
        )
        return notification

    def list_for_order(self, order_id: int) -> list[Notification]:
        return self.repo.list_for_order(order_id)
