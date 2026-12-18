from datetime import datetime

from src.extensions import db


class Message(db.Model):
    __tablename__ = "message"

    message_id = db.Column(
        db.Integer,
        primary_key=True
    )

    application_id = db.Column(
        db.Integer,
        db.ForeignKey("application.application_id"),
        nullable=False
    )

    sender_user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.user_id"),
        nullable=False
    )

    receiver_user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.user_id"),
        nullable=False
    )

    content = db.Column(
        db.Text,
        nullable=False
    )

    sent_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    read_at = db.Column(
        db.DateTime,
        nullable=True
    )

    application = db.relationship(
        "Application",
        back_populates="messages"
    )

    sender = db.relationship(
        "User",
        foreign_keys=[sender_user_id],
        back_populates="sent_messages"
    )

    receiver = db.relationship(
        "User",
        foreign_keys=[receiver_user_id],
        back_populates="received_messages"
    )