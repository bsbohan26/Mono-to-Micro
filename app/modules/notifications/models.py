"""Notification model. Records a notification emitted for an order."""

from sqlalchemy import Column, DateTime, ForeignKey, Integer, String, func

from app.core.db import Base


class Notification(Base):
    __tablename__ = "notifications"

    id = Column(Integer, primary_key=True, index=True)
    order_id = Column(Integer, ForeignKey("orders.id"), nullable=False, index=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=False, index=True)
    channel = Column(String, nullable=False, default="email")
    message = Column(String, nullable=False)
    created_at = Column(DateTime(timezone=True), server_default=func.now())
