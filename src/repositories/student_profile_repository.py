
from src.extensions import db
from src.models.student_profile import StudentProfile


class StudentProfileRepository:

    @staticmethod
    def get_by_user_id(user_id):
        return StudentProfile.query.filter_by(
            user_id=user_id
        ).first()

    @staticmethod
    def commit():
        db.session.commit()

    @staticmethod
    def rollback():
        db.session.rollback()
