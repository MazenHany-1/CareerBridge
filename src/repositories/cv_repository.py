
from src.extensions import db
from src.models.cv import CV
from src.models.student_profile import StudentProfile


class CVRepository:

    @staticmethod
    def get_student_by_user_id(user_id):
        return StudentProfile.query.filter_by(
            user_id=user_id
        ).first()

    @staticmethod
    def get_student_by_id(student_id):
        return db.session.get(StudentProfile, student_id)

    @staticmethod
    def get_by_student_id(student_id):
        return CV.query.filter_by(
            student_id=student_id
        ).first()

    @staticmethod
    def add(cv):
        db.session.add(cv)

    @staticmethod
    def delete(cv):
        db.session.delete(cv)

    @staticmethod
    def commit():
        db.session.commit()

    @staticmethod
    def rollback():
        db.session.rollback()
