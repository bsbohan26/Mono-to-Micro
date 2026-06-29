"""Standalone notification worker.

Run as its own process:
    python -m app.modules.notifications.consumer

Blocks on the orders:created Redis channel and calls NotificationService
for each event. Each event gets its own session, opened and closed per event.
"""

import logging

from app.core.db import SessionLocal
from app.core.events import ORDER_CREATED_CHANNEL, consume
from app.core.logging import configure_logging
from app.modules.notifications.service import NotificationService

configure_logging()
logger = logging.getLogger(__name__)


def run() -> None:
    logger.info("Notification consumer started, listening on %s", ORDER_CREATED_CHANNEL)
    while True:
        payload = consume(ORDER_CREATED_CHANNEL)
        if payload is None:
            continue
        session = SessionLocal()
        try:
            NotificationService(session).notify_order_created(payload)
        except Exception:
            logger.exception("Failed to process event payload=%s", payload)
        finally:
            session.close()


if __name__ == "__main__":
    run()
