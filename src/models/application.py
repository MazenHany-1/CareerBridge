
from datetime import datetime

from src.extensions import db
from src.models.enums import ApplicationStatus


class Application(db.Model):
    __tablename__ = "application"

    __table_args__ = (
        db.UniqueConstraint(
            "student_id",
            "opportunity_id",
            name="uq_student_opportunity"
        ),
    )

    application_id = db.Column(
        db.Integer,
        primary_key=True
    )

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("student.student_id"),
        nullable=False
    )

    opportunity_id = db.Column(
        db.Integer,
        db.ForeignKey("opportunity.opportunity_id"),
        nullable=False
    )

    cv_id = db.Column(
        db.Integer,
        db.ForeignKey("cv.cv_id"),
        nullable=True
    )

    submitted_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    status = db.Column(
        db.Enum(ApplicationStatus),
        default=ApplicationStatus.SUBMITTED,
        nullable=False
    )

    cover_letter = db.Column(db.Text)

    student = db.relationship(
        "StudentProfile",
        back_populates="applications"
    )

    opportunity = db.relationship(
        "Opportunity",
        back_populates="applications"
    )

    cv = db.relationship(
        "CV"
    )

    messages = db.relationship(
        "Message",
        back_populates="application"
    )
