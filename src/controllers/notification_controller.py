from datetime import datetime

from flask import (
    render_template,
    session,
    flash,
    redirect,
    url_for,
)

from sqlalchemy.exc import SQLAlchemyError

from src.repositories.notification_repository import NotificationRepository


class NotificationController:

    @staticmethod
    def notifications():
        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        notifications = NotificationRepository.get_by_user_id(user_id)

        unread_count = sum(
            1 for notification in notifications
            if notification.read_at is None
        )

        return render_template(
            "student/notifications.html",
            notifications=notifications,
            unread_count=unread_count
        )

    @staticmethod
    def mark_as_read(notification_id):
        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        notification = NotificationRepository.get_by_id_and_user(
            notification_id,
            user_id
        )

        if notification.read_at is None:
            try:
                notification.read_at = datetime.utcnow()
                NotificationRepository.commit()

                flash("Notification marked as read.", "success")

            except SQLAlchemyError:
                NotificationRepository.rollback()
                flash("Could not update notification.", "error")

        return redirect(url_for("notification.notifications"))