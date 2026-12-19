from src.extensions import db
from src.models.opportunity import Opportunity
from src.models.category import Category
from src.models.employer_profile import EmployerProfile
from src.models.enums import OpportunityStatus


class OpportunityRepository:
    """Handles database operations related to opportunities and employers."""

    # ---------- Opportunity queries ----------

    @staticmethod
    def get_open_opportunities():
        return Opportunity.query.filter_by(
            status=OpportunityStatus.OPEN
        ).order_by(
            Opportunity.created_at.desc()
        ).all()

    @staticmethod
    def get_opportunity_by_id(opportunity_id):
        return db.session.get(Opportunity, opportunity_id)

    @staticmethod
    def get_opportunity_by_id_or_company(opportunity_id, company_id):
        return Opportunity.query.filter_by(
            opportunity_id=opportunity_id,
            company_id=company_id
        ).first()

    @staticmethod
    def get_opportunities_by_company(company_id):
        return Opportunity.query.filter_by(
            company_id=company_id
        ).order_by(
            Opportunity.created_at.desc()
        ).all()

    # ---------- Employer queries ----------

    @staticmethod
    def get_employer_by_user_id(user_id):
        return EmployerProfile.query.filter_by(
            user_id=user_id
        ).first()

    @staticmethod
    def get_employer_by_id(company_id):
        return db.session.get(EmployerProfile, company_id)

    # ---------- Category queries ----------

    @staticmethod
    def get_all_categories():
        return Category.query.order_by(
            Category.category_name
        ).all()

    @staticmethod
    def get_category_by_id(category_id):
        return db.session.get(Category, category_id)

    # ---------- Database operations ----------

    @staticmethod
    def add(opportunity):
        db.session.add(opportunity)

    @staticmethod
    def commit():
        db.session.commit()

    @staticmethod
    def rollback():
        db.session.rollback()