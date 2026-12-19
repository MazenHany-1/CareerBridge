
from src.models.employer_profile import EmployerProfile
from src.extensions import db


class EmployerProfileRepository:

    @staticmethod
    def get_by_user_id(user_id):
        return EmployerProfile.query.filter_by(
            user_id=user_id
        ).first()

    @staticmethod
    def commit():
        db.session.commit()

    @staticmethod
    def rollback():
        db.session.rollback()
