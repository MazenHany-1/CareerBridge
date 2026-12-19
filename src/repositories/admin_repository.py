from src.extensions import db
from sqlalchemy import or_

from src.models.user import User
from src.models.employer_profile import EmployerProfile
from src.models.opportunity import Opportunity
from src.models.application import Application
from src.models.notification import Notification
from src.models.category import Category
from src.models.skill import Skill
from src.models.message import Message

from src.models.enums import VerificationStatus, UserRole


class AdminRepository:
    """All database access for the admin module."""

    # Dashboard
    @staticmethod
    def count_users_by_role(role):
        return User.query.filter_by(role=role).count()

    @staticmethod
    def count_all_managed_users():
        return User.query.filter(
            User.role.in_([UserRole.STUDENT, UserRole.EMPLOYER])
        ).count()

    @staticmethod
    def count_pending_companies():
        return EmployerProfile.query.filter_by(
            verification_status=VerificationStatus.PENDING
        ).count()

    @staticmethod
    def count_opportunities():
        return Opportunity.query.count()

    @staticmethod
    def count_opportunities_by_type(opportunity_type):
        return Opportunity.query.filter_by(type=opportunity_type).count()

    @staticmethod
    def count_applications():
        return Application.query.count()

    # Employer approval
    @staticmethod
    def get_pending_companies():
        return EmployerProfile.query.filter_by(
            verification_status=VerificationStatus.PENDING
        ).order_by(EmployerProfile.company_id.desc()).all()

    @staticmethod
    def get_company_by_id(company_id):
        return db.session.get(EmployerProfile, company_id)

    # Users
    @staticmethod
    def get_users_by_role(role):
        return User.query.filter_by(role=role).order_by(
            User.user_id.desc()
        ).all()

    @staticmethod
    def get_user_by_id(user_id):
        return db.session.get(User, user_id)

    @staticmethod
    def get_user_by_id_and_role(user_id, role):
        return User.query.filter_by(user_id=user_id, role=role).first()

    @staticmethod
    def get_user_by_email_excluding_id(email, user_id):
        return User.query.filter(
            User.email == email,
            User.user_id != user_id
        ).first()

    # Employer deletion checks
    @staticmethod
    def get_opportunity_by_company_id(company_id):
        return Opportunity.query.filter_by(company_id=company_id).first()

    @staticmethod
    def get_message_for_user(user_id):
        return Message.query.filter(
            or_(
                Message.sender_user_id == user_id,
                Message.receiver_user_id == user_id
            )
        ).first()

    @staticmethod
    def delete_user_notifications(user_id):
        Notification.query.filter_by(user_id=user_id).delete(
            synchronize_session=False
        )

    # Categories
    @staticmethod
    def get_all_categories():
        return Category.query.order_by(Category.category_id.desc()).all()

    @staticmethod
    def get_category_by_id(category_id):
        return db.session.get(Category, category_id)

    @staticmethod
    def get_category_by_name(category_name):
        return Category.query.filter_by(category_name=category_name).first()

    @staticmethod
    def get_category_by_name_excluding_id(category_name, category_id):
        return Category.query.filter(
            Category.category_name == category_name,
            Category.category_id != category_id
        ).first()

    # Skills
    @staticmethod
    def get_all_skills():
        return Skill.query.order_by(Skill.skill_id.desc()).all()

    @staticmethod
    def get_skill_by_id(skill_id):
        return db.session.get(Skill, skill_id)

    @staticmethod
    def get_skill_by_name(skill_name):
        return Skill.query.filter_by(skill_name=skill_name).first()

    @staticmethod
    def get_skill_by_name_excluding_id(skill_name, skill_id):
        return Skill.query.filter(
            Skill.skill_name == skill_name,
            Skill.skill_id != skill_id
        ).first()

    # Notifications
    @staticmethod
    def get_users_for_audience(audience):
        query = User.query

        if audience == "ALL":
            return query.filter(
                User.role.in_([UserRole.STUDENT, UserRole.EMPLOYER])
            ).all()
        if audience == "STUDENTS":
            return query.filter_by(role=UserRole.STUDENT).all()
        if audience == "EMPLOYERS":
            return query.filter_by(role=UserRole.EMPLOYER).all()
        return None

    @staticmethod
    def get_announcement_notifications(notification_type):
        return Notification.query.filter_by(
            notification_type=notification_type
        ).order_by(Notification.created_at.desc()).all()

    # Writes
    @staticmethod
    def add(item):
        db.session.add(item)

    @staticmethod
    def add_all(items):
        db.session.add_all(items)

    @staticmethod
    def delete(item):
        db.session.delete(item)

    @staticmethod
    def commit():
        db.session.commit()

    @staticmethod
    def rollback():
        db.session.rollback()
