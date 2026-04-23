from sqlalchemy.orm import Session
from app.core.exceptions import NotFoundError
from app.models.notification import Notification
from app.repositories.notification_repository import NotificationRepository


class NotificationService:
    def __init__(self, db: Session):
        self.db = db
        self.notifications = NotificationRepository(db)

    def list_for_user(self, user_id: int, unread_only: bool = False) -> list[Notification]:
        return self.notifications.list_for_user(user_id, unread_only=unread_only)

    def mark_read(self, user_id: int, notification_id: int) -> Notification:
        notif = self.notifications.get(notification_id)
        if notif is None or notif.user_id != user_id:
            raise NotFoundError("Notification not found")

        notif.read = True
        self.db.commit()
        self.db.refresh(notif)
        return notif