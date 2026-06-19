"""Notification business logic.

EXTRACTION TARGET. This module is the one the Catio guide pulls out into its own
service, so its coupling to the rest of the monolith is intentional and visible:

- it imports the orders and users repositories DIRECTLY to read their data
- it uses the shared Redis client for a dedup key (`notif:sent:{order_id}`)
- it uses the shared session via NotificationRepository to persist a record

When extracted, these direct cross-module reads become the seams to replace
with API calls or events. Leave the coupling here on purpose.
"""

import logging

from sqlalchemy.orm import Session

from app.core.cache import redis_client
from app.modules.notifications.models import Notification
from app.modules.notifications.repository import NotificationRepository
from app.modules.orders.repository import OrderRepository
from app.modules.users.repository import UserRepository

logger = logging.getLogger(__name__)

# Redis dedup key prefix: prevents sending the same order notification twice.
DEDUP_PREFIX = "notif:sent:"
DEDUP_TTL_SECONDS = 86400


class NotificationService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.repo = NotificationRepository(session)
        # Direct coupling to sibling modules — the seam the guide will cut.
        self.orders = OrderRepository(session)
        self.users = UserRepository(session)

    def notify_order_created(self, order_id: int) -> Notification | None:
        """Send (and record) one notification for a newly created order.

        Idempotent via the Redis dedup key, so repeated calls for the same order
        do not produce duplicate notifications.
        """
        dedup_key = f"{DEDUP_PREFIX}{order_id}"
        if redis_client.get(dedup_key):
            logger.info("Skipping duplicate notification for order_id=%s", order_id)
            return None

        order = self.orders.get(order_id)
        if not order:
            logger.warning("No order found for order_id=%s; nothing to notify", order_id)
            return None

        user = self.users.get(order.user_id)
        if not user:
            logger.warning("No user found for user_id=%s; nothing to notify", order.user_id)
            return None

        message = f"Hi {user.name}, your order #{order.id} for {order.item} was received."
        notification = self.repo.create(
            order_id=order.id, user_id=user.id, channel="email", message=message
        )

        # Mark as sent so the dedup guard above short-circuits future calls.
        redis_client.set(dedup_key, "1", ex=DEDUP_TTL_SECONDS)
        logger.info(
            "Sent notification id=%s for order_id=%s to user_id=%s",
            notification.id,
            order.id,
            user.id,
        )
        return notification

    def list_for_order(self, order_id: int) -> list[Notification]:
        return self.repo.list_for_order(order_id)
