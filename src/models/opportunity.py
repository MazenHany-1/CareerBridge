from datetime import datetime

from src.extensions import db
from src.models.enums import OpportunityType, OpportunityStatus


class Opportunity(db.Model):
    __tablename__ = "opportunity"

    opportunity_id = db.Column(
        db.Integer,
        primary_key=True
    )

    company_id = db.Column(
        db.Integer,
        db.ForeignKey("company.company_id"),
        nullable=False
    )

    category_id = db.Column(
        db.Integer,
        db.ForeignKey("category.category_id"),
        nullable=False
    )

    title = db.Column(
        db.String(150),
        nullable=False
    )

    description = db.Column(
        db.Text,
        nullable=False
    )

    requirements = db.Column(
        db.Text,
        nullable=False
    )

    location = db.Column(
        db.String(100),
        nullable=True
    )

    type = db.Column(
        db.Enum(OpportunityType),
        nullable=False
    )

    duration = db.Column(
        db.String(50),
        nullable=True
    )

    deadline = db.Column(
        db.Date,
        nullable=False
    )

    status = db.Column(
        db.Enum(OpportunityStatus),
        default=OpportunityStatus.OPEN,
        nullable=False
    )

    created_at = db.Column(
        db.DateTime,
        default=datetime.utcnow,
        nullable=False
    )

    company = db.relationship(
        "EmployerProfile",
        back_populates="opportunities"
    )

    category = db.relationship(
        "Category",
        back_populates="opportunities"
    )

    applications = db.relationship(
        "Application",
        back_populates="opportunity"
    )

    opportunity_skills = db.relationship(
        "OpportunitySkill",
        back_populates="opportunity"
    )