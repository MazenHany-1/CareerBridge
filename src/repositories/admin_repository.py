
from src.extensions import db

from src.models.user import User
from src.models.employer_profile import EmployerProfile
from src.models.opportunity import Opportunity
from src.models.application import Application
from src.models.notification import Notification
from src.models.category import Category
from src.models.skill import Skill

from src.models.enums import (
    VerificationStatus,
    UserRole
)


class AdminRepository:
    """Handles database operations for admin functionality."""

    @staticmethod
    def count_users_by_role(role):
        return User.query.filter_by(role=role).count()

    @staticmethod
    def count_pending_companies():
        return EmployerProfile.query.filter_by(
            verification_status=VerificationStatus.PENDING
        ).count()

    @staticmethod
    def count_opportunities():
        return Opportunity.query.count()

    @staticmethod
    def count_applications():
        return Application.query.count()

    @staticmethod
    def get_pending_companies():
        return EmployerProfile.query.filter_by(
            verification_status=VerificationStatus.PENDING
        ).order_by(
            EmployerProfile.company_id.desc()
        ).all()

    @staticmethod
    def get_company_by_id(company_id):
        return db.session.get(EmployerProfile, company_id)

    @staticmethod
    def get_users_by_role(role):
        return User.query.filter_by(
            role=role
        ).order_by(
            User.user_id.desc()
        ).all()

    @staticmethod
    def get_all_categories():
        return Category.query.order_by(
            Category.category_id.desc()
        ).all()

    @staticmethod
    def get_all_skills():
        return Skill.query.order_by(
            Skill.skill_id.desc()
        ).all()

    @staticmethod
    def get_user_by_id(user_id):
        return db.session.get(User, user_id)

    @staticmethod
    def add_notification(notification):
        db.session.add(notification)

    @staticmethod
    def commit():
        db.session.commit()

    @staticmethod
    def rollback():
        db.session.rollback()
