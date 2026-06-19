"""Order HTTP layer. Wires requests to OrderService; holds no business logic."""

from decimal import Decimal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.db import get_session
from app.modules.orders.service import OrderService

router = APIRouter(prefix="/orders", tags=["orders"])


class OrderCreate(BaseModel):
    user_id: int
    item: str
    amount: Decimal


class OrderOut(BaseModel):
    id: int
    user_id: int
    item: str
    amount: Decimal
    status: str

    class Config:
        from_attributes = True


@router.get("/{order_id}", response_model=OrderOut)
def get_order(order_id: int, session: Session = Depends(get_session)) -> OrderOut:
    order = OrderService(session).get_order(order_id)
    if not order:
        raise HTTPException(status_code=404, detail="Order not found")
    return order


@router.get("", response_model=list[OrderOut])
def list_orders(
    user_id: int, session: Session = Depends(get_session)
) -> list[OrderOut]:
    return OrderService(session).list_orders(user_id)


@router.post("", response_model=OrderOut, status_code=201)
def create_order(
    payload: OrderCreate, session: Session = Depends(get_session)
) -> OrderOut:
    try:
        return OrderService(session).create_order(
            payload.user_id, payload.item, payload.amount
        )
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
