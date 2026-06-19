"""Trivial test establishing the project's test convention.

Uses an in-memory SQLite session so no live Postgres is required. Services and
repositories take a session, which makes them straightforward to unit test.
"""

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.db import Base
from app.modules.users.models import User  # noqa: F401 (registers table on Base)
from app.modules.users.service import UserService


def make_session():
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine, tables=[User.__table__])
    return sessionmaker(bind=engine, future=True)()


def test_create_and_get_user():
    session = make_session()
    service = UserService(session)

    created = service.create_user(email="alice@example.com", name="Alice")
    fetched = service.get_user(created.id)

    assert fetched is not None
    assert fetched.email == "alice@example.com"
    assert fetched.name == "Alice"


def test_duplicate_email_rejected():
    session = make_session()
    service = UserService(session)

    service.create_user(email="bob@example.com", name="Bob")
    try:
        service.create_user(email="bob@example.com", name="Bob Again")
        assert False, "expected ValueError on duplicate email"
    except ValueError:
        pass
