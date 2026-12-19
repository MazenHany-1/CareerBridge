from src.extensions import db
from src.models.enums import UserRole, AccountStatus


class User(db.Model):
    __tablename__ = "user"

    user_id = db.Column(
        db.Integer,
        primary_key=True
    )

    name = db.Column(
        db.String(100),
        nullable=False
    )

    email = db.Column(
        db.String(150),
        unique=True,
        nullable=False
    )

    password_hash = db.Column(
        db.String(255),
        nullable=False
    )

    role = db.Column(
        db.Enum(UserRole),
        nullable=False
    )

    account_status = db.Column(
        db.Enum(AccountStatus),
        nullable=False,
        default=AccountStatus.ACTIVE
    )

    student_profile = db.relationship(
        "StudentProfile",
        back_populates="user",
        uselist=False
    )

    employer_profile = db.relationship(
        "EmployerProfile",
        back_populates="user",
        uselist=False
    )

    sent_messages = db.relationship(
        "Message",
        foreign_keys="Message.sender_user_id",
        back_populates="sender"
    )

    received_messages = db.relationship(
        "Message",
        foreign_keys="Message.receiver_user_id",
        back_populates="receiver"
    )

    notifications = db.relationship(
        "Notification",
        back_populates="user"
    )