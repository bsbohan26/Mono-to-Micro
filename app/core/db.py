"""Shared SQLAlchemy engine and session factory.

This is the single source of database sessions for the whole monolith. Modules
must obtain sessions through `get_session` (FastAPI dependency) or `SessionLocal`
directly in services/tests, never by constructing their own engine.
"""

from collections.abc import Iterator

from sqlalchemy import create_engine
from sqlalchemy.orm import Session, declarative_base, sessionmaker

from app.core.config import settings

# One engine per process. `future=True` opts into SQLAlchemy 2.0 style usage.
engine = create_engine(settings.DATABASE_URL, future=True)

# One configured session factory shared by every module.
SessionLocal = sessionmaker(bind=engine, autoflush=False, autocommit=False, future=True)

# Declarative base that all module models inherit from, so a single
# `Base.metadata` describes the entire schema.
Base = declarative_base()


def get_session() -> Iterator[Session]:
    """FastAPI dependency that yields a session and always closes it."""
    session = SessionLocal()
    try:
        yield session
    finally:
        session.close()
