"""Centralized logging configuration.

`configure_logging()` is called once from main.py at startup. Modules obtain a
logger via `logging.getLogger(__name__)` and inherit this configuration; they do
not set up their own handlers.
"""

import logging

from app.core.config import settings


def configure_logging() -> None:
    """Apply a consistent log format and level across the whole service."""
    logging.basicConfig(
        level=settings.LOG_LEVEL,
        format="%(asctime)s %(levelname)s [%(name)s] %(message)s",
    )
    logging.getLogger(__name__).info(
        "Logging configured for service=%s level=%s",
        settings.SERVICE_NAME,
        settings.LOG_LEVEL,
    )
