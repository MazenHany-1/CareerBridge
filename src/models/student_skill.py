from src.extensions import db


class StudentSkill(db.Model):
    __tablename__ = "student_skill"

    student_id = db.Column(
        db.Integer,
        db.ForeignKey("student.student_id"),
        primary_key=True
    )
    skill_id = db.Column(
        db.Integer,
        db.ForeignKey("skill.skill_id"),
        primary_key=True
    )

    student = db.relationship(
        "StudentProfile",
        back_populates="student_skills"
    )
    skill = db.relationship(
        "Skill",
        back_populates="student_skills"
    )
