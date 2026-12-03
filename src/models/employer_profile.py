from src.extensions import db
from src.models.enums import VerificationStatus

class EmployerProfile(db.Model):
    __tablename__ = "company"

    company_id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey("user.user_id"), unique=True, nullable=False)
    company_name = db.Column(db.String(150), nullable=False)
    website = db.Column(db.String(255))
    logo = db.Column(db.String(255))
    description = db.Column(db.Text)
    contact_info = db.Column(db.String(255))
    verification_status = db.Column(db.Enum(VerificationStatus), default=VerificationStatus.PENDING, nullable=False)

    user = db.relationship("User", back_populates="employer_profile")
    opportunities = db.relationship("Opportunity", back_populates="company")
