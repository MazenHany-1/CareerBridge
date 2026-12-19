
from src.extensions import db

from src.models.application import Application
from src.models.opportunity import Opportunity
from src.models.student_profile import StudentProfile
from src.models.employer_profile import EmployerProfile


class ApplicationRepository:
    """Handles database operations for applications and related records."""

    # ---------- Student queries ----------

    @staticmethod
    def get_student_by_id(student_id):
        return db.session.get(StudentProfile, student_id)

    @staticmethod
    def get_student_by_user_id(user_id):
        return StudentProfile.query.filter_by(
            user_id=user_id
        ).first()

    @staticmethod
    def get_applications_by_student_user_id(user_id):
        return (
            Application.query
            .join(Application.student)
            .filter(StudentProfile.user_id == user_id)
            .order_by(Application.submitted_at.desc())
            .all()
        )

    @staticmethod
    def get_application_by_student(application_id, student_id):
        return Application.query.filter_by(
            application_id=application_id,
            student_id=student_id
        ).first()

    # ---------- Employer queries ----------

    @staticmethod
    def get_employer_by_user_id(user_id):
        return EmployerProfile.query.filter_by(
            user_id=user_id
        ).first()

    @staticmethod
    def get_applications_by_company(company_id):
        return (
            Application.query
            .join(Opportunity)
            .filter(Opportunity.company_id == company_id)
            .order_by(Application.submitted_at.desc())
            .all()
        )

    @staticmethod
    def get_application_by_company(application_id, company_id):
        return (
            Application.query
            .join(Opportunity)
            .filter(
                Application.application_id == application_id,
                Opportunity.company_id == company_id
            )
            .first()
        )

    @staticmethod
    def get_opportunities_by_company(company_id):
        return Opportunity.query.filter_by(
            company_id=company_id
        ).all()

    # ---------- Opportunity queries ----------

    @staticmethod
    def get_opportunity_by_id(opportunity_id):
        return db.session.get(Opportunity, opportunity_id)

    # ---------- Application queries ----------

    @staticmethod
    def get_existing_application(student_id, opportunity_id):
        return Application.query.filter_by(
            student_id=student_id,
            opportunity_id=opportunity_id
        ).first()

    # ---------- Database operations ----------

    @staticmethod
    def add_application(application):
        db.session.add(application)

    @staticmethod
    def add_notification(notification):
        db.session.add(notification)

    @staticmethod
    def commit():
        db.session.commit()

    @staticmethod
    def rollback():
        db.session.rollback()
