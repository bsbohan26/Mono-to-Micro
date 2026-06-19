"""Trivial test for the orders repository.

Exercises the repository layer directly against in-memory SQLite, so it needs
neither Postgres nor Redis. This keeps the test focused on the persistence
convention shared across modules.
"""

from decimal import Decimal

from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.core.db import Base
from app.modules.orders.models import Order  # noqa: F401 (registers table on Base)
from app.modules.orders.repository import OrderRepository
from app.modules.users.models import User  # noqa: F401 (registers table on Base)


def make_session():
    engine = create_engine("sqlite:///:memory:", future=True)
    Base.metadata.create_all(engine, tables=[User.__table__, Order.__table__])
    return sessionmaker(bind=engine, future=True)()


def test_create_and_list_orders():
    session = make_session()
    repo = OrderRepository(session)

    repo.create(user_id=1, item="Widget", amount=Decimal("9.99"))
    repo.create(user_id=1, item="Gadget", amount=Decimal("19.99"))

    orders = repo.list_for_user(1)

    assert len(orders) == 2
    assert {o.item for o in orders} == {"Widget", "Gadget"}
    assert orders[0].status == "created"
