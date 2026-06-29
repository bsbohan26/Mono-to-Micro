"""Order business logic.

Demonstrates two shared-infra conventions at once:
- the shared SQLAlchemy session (via OrderRepository)
- the shared Redis client for a cached user lookup

On creation it publishes an order.created event to Redis; the Notification
service consumes it asynchronously.
"""

import json
import logging
from decimal import Decimal

from sqlalchemy.orm import Session

from app.core.cache import redis_client
from app.core.events import ORDER_CREATED_CHANNEL, publish
from app.modules.orders.models import Order
from app.modules.orders.repository import OrderRepository
from app.modules.users.repository import UserRepository

logger = logging.getLogger(__name__)

USER_CACHE_PREFIX = "user:"
USER_CACHE_TTL_SECONDS = 300


class OrderService:
    def __init__(self, session: Session) -> None:
        self.session = session
        self.repo = OrderRepository(session)
        self.users = UserRepository(session)

    def get_cached_user(self, user_id: int) -> dict | None:
        """Read a user via Redis, falling back to Postgres on a cache miss."""
        key = f"{USER_CACHE_PREFIX}{user_id}"
        cached = redis_client.get(key)
        if cached:
            logger.debug("User cache hit for id=%s", user_id)
            return json.loads(cached)

        user = self.users.get(user_id)
        if not user:
            return None

        payload = {"id": user.id, "email": user.email, "name": user.name}
        redis_client.set(key, json.dumps(payload), ex=USER_CACHE_TTL_SECONDS)
        logger.debug("User cache populated for id=%s", user_id)
        return payload

    def get_order(self, order_id: int) -> Order | None:
        return self.repo.get(order_id)

    def list_orders(self, user_id: int) -> list[Order]:
        return self.repo.list_for_user(user_id)

    def create_order(self, user_id: int, item: str, amount: Decimal) -> Order:
        user = self.get_cached_user(user_id)
        if not user:
            raise ValueError(f"User {user_id} does not exist")

        order = self.repo.create(user_id=user_id, item=item, amount=amount)
        logger.info("Created order id=%s for user_id=%s", order.id, user_id)

        publish(ORDER_CREATED_CHANNEL, {
            "order_id": order.id,
            "user_id": user["id"],
            "item": order.item,
            "user_name": user["name"],
        })
        return order
