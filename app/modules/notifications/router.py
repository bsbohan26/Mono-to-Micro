"""Notification HTTP layer. Wires requests to NotificationService.

The POST endpoint now accepts an explicit event payload so the router does
not need to import Orders or Users to look up order/user data.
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


class OrderCreatedPayload(BaseModel):
    user_id: int
    item: str
    user_name: str


@router.get("/order/{order_id}", response_model=list[NotificationOut])
def list_for_order(
    order_id: int, session: Session = Depends(get_session)
) -> list[NotificationOut]:
    return NotificationService(session).list_for_order(order_id)


@router.post("/order/{order_id}", response_model=NotificationOut, status_code=201)
def notify_order(
    order_id: int,
    body: OrderCreatedPayload,
    session: Session = Depends(get_session),
) -> NotificationOut:
    payload = {"order_id": order_id, **body.model_dump()}
    notification = NotificationService(session).notify_order_created(payload)
    if not notification:
        raise HTTPException(
            status_code=409,
            detail="Notification already sent or order/user not found",
        )
    return notification
