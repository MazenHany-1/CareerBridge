
from flask import render_template, session
from src.models.notification import Notification


class NotificationController:

    @staticmethod
    def notifications():
        user_id = session.get("user_id")

        notifications = (
            Notification.query
            .filter_by(user_id=user_id)
            .order_by(Notification.created_at.desc())
            .all()
        )

        return render_template(
            "student/notifications.html",
            notifications=notifications
        )

    @staticmethod
    def employer_notifications():
        user_id = session.get("user_id")

        notifications = (
            Notification.query
            .filter_by(user_id=user_id)
            .order_by(Notification.created_at.desc())
            .all()
        )

        return render_template(
            "employer/notifications.html",
            notifications=notifications
        )
