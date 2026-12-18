from datetime import datetime

from src.extensions import db
from src.models.enums import NotificationType


class Notification(db.Model):
    __tablename__ = "notification"

    notification_id = db.Column(
        db.Integer,
        primary_key=True
    )

    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.user_id"),
        nullable=False
    )

    message = db.Column(
        db.Text,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    read_at = db.Column(
        db.DateTime,
        nullable=True
    )

    notification_type = db.Column(
        db.Enum(NotificationType),
        nullable=False
    )

    user = db.relationship(
        "User",
        back_populates="notifications"
    )