"""Order persistence. Pure data access over an injected session."""

from decimal import Decimal

from sqlalchemy.orm import Session

from app.modules.orders.models import Order


class OrderRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, order_id: int) -> Order | None:
        return self.session.get(Order, order_id)

    def list_for_user(self, user_id: int) -> list[Order]:
        return self.session.query(Order).filter(Order.user_id == user_id).all()

    def create(self, user_id: int, item: str, amount: Decimal) -> Order:
        order = Order(user_id=user_id, item=item, amount=amount)
        self.session.add(order)
        self.session.commit()
        self.session.refresh(order)
        return order
