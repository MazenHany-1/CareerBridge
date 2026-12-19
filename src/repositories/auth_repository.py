
from src.extensions import db
from src.models.user import User
from src.models.student_profile import StudentProfile
from src.models.employer_profile import EmployerProfile
from sqlalchemy import func


class AuthRepository:

    @staticmethod
    def get_user_by_email(email):
        return User.query.filter_by(email=email).first()

    @staticmethod
    def get_employer_by_user_id(user_id):
        return EmployerProfile.query.filter_by(
            user_id=user_id
        ).first()

    @staticmethod
    def get_company_by_name(company_name):
        return EmployerProfile.query.filter(
            func.lower(func.trim(EmployerProfile.company_name))
            == company_name.lower()
        ).first()

    @staticmethod
    def add_user(user):
        db.session.add(user)

    @staticmethod
    def flush():
        db.session.flush()

    @staticmethod
    def add_student_profile(user_id):
        profile = StudentProfile(user_id=user_id)
        db.session.add(profile)
        return profile

    @staticmethod
    def add_employer_profile(user_id, company_name, verification_status):
        profile = EmployerProfile(
            user_id=user_id,
            company_name=company_name,
            verification_status=verification_status
        )
        db.session.add(profile)
        return profile

    @staticmethod
    def commit():
        db.session.commit()

    @staticmethod
    def rollback():
        db.session.rollback()
