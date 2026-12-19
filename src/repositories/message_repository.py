from src.extensions import db
from src.models.message import Message
from src.models.application import Application
from src.models.employer_profile import EmployerProfile


class MessageRepository:
    """Handles database operations for application conversations."""

    @staticmethod
    def get_application_by_id(application_id):
        return Application.query.filter_by(
            application_id=application_id
        ).first()

    @staticmethod
    def get_employer_by_user_id(user_id):
        return EmployerProfile.query.filter_by(user_id=user_id).first()

    @staticmethod
    def get_employer_by_company_id(company_id):
        return EmployerProfile.query.filter_by(company_id=company_id).first()

    @staticmethod
    def get_applications_by_student_user_id(user_id):
        return Application.query.filter(
            Application.student.has(user_id=user_id)
        ).order_by(Application.submitted_at.desc()).all()

    @staticmethod
    def get_applications_by_company_id(company_id):
        return Application.query.filter(
            Application.opportunity.has(company_id=company_id)
        ).order_by(Application.submitted_at.desc()).all()

    @staticmethod
    def get_messages_by_application_id(application_id):
        return Message.query.filter_by(
            application_id=application_id
        ).order_by(Message.sent_at.asc()).all()

    @staticmethod
    def get_unread_messages(application_id, receiver_user_id):
        return Message.query.filter_by(
            application_id=application_id,
            receiver_user_id=receiver_user_id,
            read_at=None
        ).all()

    @staticmethod
    def add_message(message):
        db.session.add(message)

    @staticmethod
    def add_notification(notification):
        db.session.add(notification)

    @staticmethod
    def commit():
        db.session.commit()

    @staticmethod
    def rollback():
        db.session.rollback()
