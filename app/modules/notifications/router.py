"""Notification HTTP layer. Wires requests to NotificationService.

Notifications are normally emitted as a side effect of creating an order, but
these endpoints let a caller re-trigger or inspect them directly.
"""

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from app.core.db import get_session
from app.modules.notifications.service import NotificationService

router = APIRouter(prefix="/notifications", tags=["notifications"])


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


@router.post("/order/{order_id}", response_model=NotificationOut, status_code=201)
def notify_order(
    order_id: int, session: Session = Depends(get_session)
) -> NotificationOut:
    notification = NotificationService(session).notify_order_created(order_id)
    if not notification:
        raise HTTPException(
            status_code=409,
            detail="Notification already sent or order/user not found",
        )
    return notification
