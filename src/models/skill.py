from src.extensions import db


class Skill(db.Model):
    __tablename__ = "skill"

    skill_id = db.Column(db.Integer, primary_key=True)
    skill_name = db.Column(
        db.String(100),
        unique=True,
        nullable=False
    )

    student_skills = db.relationship(
        "StudentSkill",
        back_populates="skill"
    )
    opportunity_skills = db.relationship(
        "OpportunitySkill",
        back_populates="skill"
    )
