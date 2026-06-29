"""Standalone consumer for `order.created` events.

Run it as its own process:

    python -m app.modules.notifications.consumer

This is the deployable seam created by the extraction. The consumer shares only
Postgres (via the shared session factory) and Redis (via the shared event
channel) with the rest of the platform -- there are no in-process imports of the
orders or users modules. It can therefore be deployed and scaled independently,
and notification work runs entirely off the order-creation request path.
"""

import logging

from app.core.db import SessionLocal
from app.core.events import ORDER_CREATED, consume
from app.core.logging import configure_logging
from app.modules.notifications.service import NotificationService

logger = logging.getLogger(__name__)


def run() -> None:
    configure_logging()
    logger.info("Notifications consumer started; waiting for %s events", ORDER_CREATED)
    while True:
        event = consume(ORDER_CREATED, timeout=5)
        if event is None:
            continue
        session = SessionLocal()
        try:
            NotificationService(session).handle_order_created(event)
        finally:
            session.close()


if __name__ == "__main__":
    run()
