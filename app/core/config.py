"""Centralized application settings, sourced from environment variables.

Every module reads configuration from this single Settings object rather than
calling os.environ directly. When the notifications module is later extracted
into its own service, it should keep using an identical Settings pattern.
"""

import os


class Settings:
    """Environment-driven settings shared across all modules."""

    def __init__(self) -> None:
        self.DATABASE_URL: str = os.getenv(
            "DATABASE_URL", "postgresql://postgres:postgres@localhost:5432/monolith"
        )
        self.REDIS_URL: str = os.getenv("REDIS_URL", "redis://localhost:6379/0")
        self.SERVICE_NAME: str = os.getenv("SERVICE_NAME", "mock-monolith")
        self.LOG_LEVEL: str = os.getenv("LOG_LEVEL", "INFO")


# Import this singleton everywhere; do not re-read os.environ in modules.
settings = Settings()
