
from src.extensions import db
from src.models.notification import Notification


class NotificationRepository:
    """Handles all database operations related to notifications."""

    @staticmethod
    def get_by_user_id(user_id):
        return (
            Notification.query
            .filter_by(user_id=user_id)
            .order_by(Notification.created_at.desc())
            .all()
        )

    @staticmethod
    def get_by_id_and_user(notification_id, user_id):
        return Notification.query.filter_by(
            notification_id=notification_id,
            user_id=user_id
        ).first_or_404()

    @staticmethod
    def get_unread_count(user_id):
        return Notification.query.filter_by(
            user_id=user_id,
            read_at=None
        ).count()

    @staticmethod
    def commit():
        db.session.commit()

    @staticmethod
    def rollback():
        db.session.rollback()
