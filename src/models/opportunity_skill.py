from src.extensions import db


class OpportunitySkill(db.Model):
    __tablename__ = "opportunity_skill"

    opportunity_id = db.Column(
        db.Integer,
        db.ForeignKey("opportunity.opportunity_id"),
        primary_key=True
    )
    skill_id = db.Column(
        db.Integer,
        db.ForeignKey("skill.skill_id"),
        primary_key=True
    )

    opportunity = db.relationship(
        "Opportunity",
        back_populates="opportunity_skills"
    )
    skill = db.relationship(
        "Skill",
        back_populates="opportunity_skills"
    )
