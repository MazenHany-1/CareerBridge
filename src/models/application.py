
from datetime import datetime, date

from src.extensions import db
from src.models.enums import ApplicationStatus, OpportunityStatus


class Application(db.Model):
    __tablename__ = "application"

    __table_args__ = (
        db.UniqueConstraint(
            "student_id",
            "opportunity_id",
            name="uq_student_opportunity"
        ),
    )

    application_id = db.Column(db.Integer, primary_key=True)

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
        nullable=False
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
        "CV",
        back_populates="applications"
    )

    messages = db.relationship(
        "Message",
        back_populates="application"
    )

    @staticmethod
    def exists(student_id, opportunity_id):
        return Application.query.filter_by(
            student_id=student_id,
            opportunity_id=opportunity_id
        ).first() is not None

    @staticmethod
    def validate_application(student_id, opportunity, cv):
        if opportunity is None:
            return "Opportunity not found."

        if opportunity.status != OpportunityStatus.OPEN:
            return "This opportunity is closed."

        if opportunity.deadline and opportunity.deadline < date.today():
            return "The application deadline has passed."

        if cv is None:
            return "Please upload your CV before applying."

        if Application.exists(student_id, opportunity.opportunity_id):
            return "You have already applied for this opportunity."

        return None

    @staticmethod
    def submit_application(student_id, opportunity_id, cv_id, cover_letter=None):
        application = Application(
            student_id=student_id,
            opportunity_id=opportunity_id,
            cv_id=cv_id,
            cover_letter=cover_letter,
            status=ApplicationStatus.SUBMITTED
        )

        db.session.add(application)
        return application

    @staticmethod
    def get_by_student(student_id):
        return (
            Application.query
            .filter_by(student_id=student_id)
            .order_by(Application.submitted_at.desc())
            .all()
        )

    def can_withdraw(self):
        return self.status in (
            ApplicationStatus.SUBMITTED,
            ApplicationStatus.UNDER_REVIEW
        )

    def withdraw_application(self):
        if not self.can_withdraw():
            return False

        self.status = ApplicationStatus.WITHDRAWN
        return True
