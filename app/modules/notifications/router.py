"""Notification HTTP layer. Wires requests to NotificationService.

Notifications are normally emitted by the consumer that reads `order.created`
events off Redis (see consumer.py). This HTTP entry point accepts the same
event shape so a notification can be (re)processed directly, and exposes a read
endpoint. It no longer reaches into the orders or users modules.
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.db import get_session
from app.modules.notifications.service import NotificationService

router = APIRouter(prefix="/notifications", tags=["notifications"])


class OrderCreatedEvent(BaseModel):
    order_id: int
    user_id: int
    user_name: str
    item: str
    user_email: str | None = None


class NotificationOut(BaseModel):
    id: int
    order_id: int
    user_id: int
    channel: str
    message: str

    class Config:
        from_attributes = True


@router.get("/order/{order_id}", response_model=list[NotificationOut])
def list_for_order(
    order_id: int, session: Session = Depends(get_session)
) -> list[NotificationOut]:
    return NotificationService(session).list_for_order(order_id)


@router.post("/handle", response_model=NotificationOut, status_code=201)
def handle_order_created(
    event: OrderCreatedEvent, session: Session = Depends(get_session)
) -> NotificationOut:
    notification = NotificationService(session).handle_order_created(event.dict())
    if not notification:
        raise HTTPException(
            status_code=409,
            detail="Notification already sent for this order",
        )
    return notification
