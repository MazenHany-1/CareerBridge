
from datetime import datetime

from flask import render_template, redirect, url_for, flash

from src.extensions import db
from src.models.opportunity import Opportunity
from src.models.category import Category
from src.models.employer_profile import EmployerProfile
from src.models.enums import OpportunityType, OpportunityStatus


class OpportunityController:

    # Member 3: Search opportunities
    @staticmethod
    def search():
        return render_template("student/opportunity_search.html")

    # Member 3: View opportunity details
    @staticmethod
    def details(opportunity_id):
        opportunity = Opportunity.query.get_or_404(opportunity_id)

        return render_template(
            "student/opportunity_details.html",
            opportunity=opportunity,
            opportunity_id=opportunity_id
        )

    # Member 2: Manage company opportunities
    @staticmethod
    def manage(company_id):
        opportunities = Opportunity.query.filter_by(
            company_id=company_id
        ).order_by(Opportunity.created_at.desc()).all()

        return render_template(
            "employer/opportunity_management.html",
            opportunities=opportunities
        )

    # Member 2: Display create/edit form
    @staticmethod
    def opportunity_form(company_id, opportunity_id=None):

        categories = Category.query.order_by(
            Category.category_name
        ).all()

        opportunity = None

        if opportunity_id is not None:
            opportunity = Opportunity.query.filter_by(
                opportunity_id=opportunity_id,
                company_id=company_id
            ).first_or_404()

        return render_template(
            "employer/opportunity_form.html",
            opportunity=opportunity,
            categories=categories,
            opportunity_types=OpportunityType
        )

    # Member 2: Create or update opportunity
    @staticmethod
    def save_opportunity(company_id, form_data, opportunity_id=None):

        company = db.session.get(EmployerProfile, company_id)

        if company is None:
            return False, "Company account was not found."

        title = form_data.get("title", "").strip()
        description = form_data.get("description", "").strip()
        requirements = form_data.get("requirements", "").strip()
        location = form_data.get("location", "").strip()
        duration = form_data.get("duration", "").strip()

        # Validate title
        if not title:
            return False, "Opportunity title is required."

        if len(title) > 150:
            return False, "Title must not exceed 150 characters."

        # Validate category
        category_id = form_data.get("category_id", type=int)

        if category_id is None:
            return False, "Please select a valid category."

        category = db.session.get(Category, category_id)

        if category is None:
            return False, "Please select a valid category."

        # Validate opportunity type
        type_value = form_data.get("type", "").upper()

        try:
            opportunity_type = OpportunityType[type_value]
        except KeyError:
            return False, "Please select a valid opportunity type."

        # Validate required fields
        if not requirements:
            return False, "Requirements are required."

        if opportunity_type == OpportunityType.JOB and not description:
            return False, "Description is required for job vacancies."

        if opportunity_type == OpportunityType.INTERNSHIP and not duration:
            return False, "Duration is required for internships."

        # Duration applies only to internships
        if opportunity_type == OpportunityType.JOB:
            duration = None

        # Validate deadline
        deadline_value = form_data.get("deadline", "").strip()

        if not deadline_value:
            return False, "Deadline is required."

        try:
            deadline = datetime.strptime(
                deadline_value, "%Y-%m-%d"
            ).date()
        except ValueError:
            return False, "Invalid deadline."

        # Find existing opportunity or create a new one
        if opportunity_id is not None:

            opportunity = Opportunity.query.filter_by(
                opportunity_id=opportunity_id,
                company_id=company_id
            ).first()

            if opportunity is None:
                return False, "Opportunity not found."

            if opportunity.status == OpportunityStatus.CLOSED:
                return False, "Closed opportunities cannot be edited."

        else:
            opportunity = Opportunity(
                company_id=company_id,
                status=OpportunityStatus.OPEN
            )
            db.session.add(opportunity)

        # Assign validated values
        opportunity.title = title
        opportunity.description = description
        opportunity.requirements = requirements
        opportunity.location = location
        opportunity.duration = duration
        opportunity.category_id = category_id
        opportunity.type = opportunity_type
        opportunity.deadline = deadline

        try:
            db.session.commit()
            return True, "Opportunity saved successfully."

        except Exception:
            db.session.rollback()
            return False, "An error occurred while saving the opportunity."

    # Member 2: Close opportunity
    @staticmethod
    def close_opportunity(company_id, opportunity_id):

        opportunity = Opportunity.query.filter_by(
            opportunity_id=opportunity_id,
            company_id=company_id
        ).first()

        if opportunity is None:
            return False, "Opportunity not found."

        if opportunity.status == OpportunityStatus.CLOSED:
            return False, "This opportunity is already closed."

        try:
            opportunity.status = OpportunityStatus.CLOSED
            db.session.commit()

            return True, "Opportunity closed successfully."

        except Exception:
            db.session.rollback()
            return False, "An error occurred while closing the opportunity."
