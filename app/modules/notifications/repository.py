"""Notification persistence. Pure data access over an injected session."""

from sqlalchemy.orm import Session

from app.modules.notifications.models import Notification


class NotificationRepository:
    def __init__(self, session: Session) -> None:
        self.session = session

    def get(self, notification_id: int) -> Notification | None:
        return self.session.get(Notification, notification_id)

    def list_for_order(self, order_id: int) -> list[Notification]:
        return (
            self.session.query(Notification)
            .filter(Notification.order_id == order_id)
            .all()
        )

    def create(
        self, order_id: int, user_id: int, channel: str, message: str
    ) -> Notification:
        notification = Notification(
            order_id=order_id, user_id=user_id, channel=channel, message=message
        )
        self.session.add(notification)
        self.session.commit()
        self.session.refresh(notification)
        return notification
