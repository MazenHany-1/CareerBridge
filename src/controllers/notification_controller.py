
from datetime import datetime

from flask import (
    render_template,
    session,
    flash,
    redirect,
    url_for,
)

from sqlalchemy.exc import SQLAlchemyError

from src.extensions import db
from src.models.notification import Notification


class NotificationController:

    @staticmethod
    def notifications():
        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        notifications = (
            Notification.query
            .filter_by(user_id=user_id)
            .order_by(Notification.created_at.desc())
            .all()
        )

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

        notification = Notification.query.filter_by(
            notification_id=notification_id,
            user_id=user_id
        ).first_or_404()

        if notification.read_at is None:
            try:
                notification.read_at = datetime.utcnow()
                db.session.commit()

                flash("Notification marked as read.", "success")

            except SQLAlchemyError:
                db.session.rollback()
                flash("Could not update notification.", "error")

        return redirect(url_for("notification.notifications"))
