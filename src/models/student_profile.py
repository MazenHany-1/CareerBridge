from src.extensions import db


class StudentProfile(db.Model):
    __tablename__ = "student"

    student_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(
        db.Integer,
        db.ForeignKey("user.user_id"),
        unique=True,
        nullable=False
    )
    university = db.Column(db.String(100))
    major = db.Column(db.String(100))
    graduation_year = db.Column(db.Integer)

    user = db.relationship(
        "User",
        back_populates="student_profile"
    )
    cv = db.relationship(
        "CV",
        back_populates="student",
        uselist=False
    )
    applications = db.relationship(
        "Application",
        back_populates="student"
    )
    student_skills = db.relationship(
        "StudentSkill",
        back_populates="student"
    )
