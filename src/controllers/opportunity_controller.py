
from datetime import date, datetime

from flask import (
    render_template,
    session,
    flash,
    redirect,
    url_for,
    current_app
)

from src.extensions import db
from src.models.opportunity import Opportunity
from src.models.category import Category
from src.models.employer_profile import EmployerProfile
from src.models.enums import (
    OpportunityType,
    OpportunityStatus,
    VerificationStatus,
    UserRole
)


class OpportunityController:

    # STUDENT: SEARCH OPEN OPPORTUNITIES

    @staticmethod
    def search():

        opportunities = Opportunity.query.filter_by(
            status=OpportunityStatus.OPEN
        ).order_by(
            Opportunity.created_at.desc()
        ).all()

        return render_template(
            "student/opportunity_search.html",
            opportunities=opportunities
        )

    # STUDENT: VIEW OPPORTUNITY DETAILS

    @staticmethod
    def details(opportunity_id):

        opportunity = Opportunity.query.get_or_404(
            opportunity_id
        )

        return render_template(
            "student/opportunity_details.html",
            opportunity=opportunity,
            opportunity_id=opportunity_id,
            today=date.today()
        )

    # EMPLOYER: MANAGE COMPANY OPPORTUNITIES

    @staticmethod
    def manage(company_id=None):

        if company_id is None:

            user_id = session.get("user_id")
            role = session.get("role")

            if not user_id:
                return redirect(url_for("auth.login"))

            if role != UserRole.EMPLOYER.value:
                flash(
                    "You are not authorized to manage opportunities.",
                    "error"
                )
                return redirect(url_for("auth.login"))

            company = EmployerProfile.query.filter_by(
                user_id=user_id
            ).first()

            if company is None:
                flash("Company profile not found.", "error")
                return redirect(url_for("employer.dashboard"))

            company_id = company.company_id

        else:

            company = db.session.get(
                EmployerProfile,
                company_id
            )

            if company is None:
                return "Company account was not found.", 404

        if company.verification_status != VerificationStatus.APPROVED:

            flash(
                "Your company account is awaiting approval.",
                "error"
            )

            return redirect(
                url_for("employer.dashboard")
            )

        categories = Category.query.order_by(
            Category.category_name
        ).all()

        opportunities = Opportunity.query.filter_by(
            company_id=company_id
        ).order_by(
            Opportunity.created_at.desc()
        ).all()

        return render_template(
            "employer/opportunity_management.html",
            categories=categories,
            opportunities=opportunities
        )

    # EMPLOYER: DISPLAY CREATE / EDIT FORM

    @staticmethod
    def opportunity_form(company_id, opportunity_id=None):

        company = db.session.get(
            EmployerProfile,
            company_id
        )

        if company is None:
            return "Company account was not found.", 404

        if company.verification_status != VerificationStatus.APPROVED:
            return "Your company account is awaiting approval.", 403

        categories = Category.query.order_by(
            Category.category_name
        ).all()

        opportunity = None

        if opportunity_id is not None:

            opportunity = Opportunity.query.filter_by(
                opportunity_id=opportunity_id,
                company_id=company_id
            ).first_or_404()

            if opportunity.status == OpportunityStatus.CLOSED:

                flash(
                    "Closed opportunities cannot be edited.",
                    "error"
                )

                return redirect(
                    url_for("employer.opportunities")
                )

        return render_template(
            "employer/opportunity_form.html",
            opportunity=opportunity,
            categories=categories,
            opportunity_types=OpportunityType
        )

    # EMPLOYER: CREATE OR UPDATE OPPORTUNITY

    @staticmethod
    def save_opportunity(
        company_id,
        form_data,
        opportunity_id=None
    ):

        company = db.session.get(
            EmployerProfile,
            company_id
        )

        if company is None:
            return False, "Company account was not found."

        if company.verification_status != VerificationStatus.APPROVED:
            return False, "Your company account is awaiting approval."

        title = form_data.get(
            "title", ""
        ).strip()

        description = form_data.get(
            "description", ""
        ).strip()

        requirements = form_data.get(
            "requirements", ""
        ).strip()

        location = form_data.get(
            "location", ""
        ).strip()

        duration = form_data.get(
            "duration", ""
        ).strip()

        # Validate title

        if not title:
            return False, "Opportunity title is required."

        if len(title) > 150:
            return False, "Title must not exceed 150 characters."

        # Validate description

        if not description:
            return False, "Description is required for this opportunity."

        if len(description) > 10000:
            return False, "Description is too long."

        # Validate requirements

        if not requirements:
            return False, "Requirements are required."

        if len(requirements) > 10000:
            return False, "Requirements are too long."

        # Validate location

        if len(location) > 255:
            return False, "Location must not exceed 255 characters."

        # Validate category

        category_id = form_data.get(
            "category_id",
            type=int
        )

        if category_id is None:
            return False, "Please select a valid category."

        category = db.session.get(
            Category,
            category_id
        )

        if category is None:
            return False, "Please select a valid category."

        # Validate opportunity type

        type_value = form_data.get(
            "type", ""
        ).strip().upper()

        try:

            opportunity_type = OpportunityType[type_value]

        except KeyError:

            return False, "Please select a valid opportunity type."

        # Validate duration

        if opportunity_type == OpportunityType.INTERNSHIP:

            if not duration:
                return False, "Duration is required for internships."

            if len(duration) > 100:
                return False, "Duration must not exceed 100 characters."

        elif opportunity_type == OpportunityType.JOB:

            duration = None

        # Validate deadline

        deadline_value = form_data.get(
            "deadline", ""
        ).strip()

        if not deadline_value:
            return False, "Deadline is required."

        try:

            deadline = datetime.strptime(
                deadline_value,
                "%Y-%m-%d"
            ).date()

        except ValueError:

            return False, "Invalid deadline."

        if deadline < date.today():
            return False, "Deadline cannot be in the past."

        # Check ownership when updating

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

        # Save opportunity data

        opportunity.title = title
        opportunity.description = description
        opportunity.requirements = requirements
        opportunity.location = location or None
        opportunity.duration = duration or None
        opportunity.category_id = category_id
        opportunity.type = opportunity_type
        opportunity.deadline = deadline

        try:

            db.session.commit()

            return True, "Opportunity saved successfully."

        except Exception:

            db.session.rollback()

            current_app.logger.exception(
                "Failed to save opportunity."
            )

            return False, (
                "An error occurred while saving the opportunity."
            )

    # EMPLOYER: CLOSE OPPORTUNITY

    @staticmethod
    def close_opportunity(company_id, opportunity_id):

        company = db.session.get(
            EmployerProfile,
            company_id
        )

        if company is None:
            return False, "Company account was not found."

        if company.verification_status != VerificationStatus.APPROVED:
            return False, "Your company account is awaiting approval."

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

            current_app.logger.exception(
                "Failed to close opportunity."
            )

            return False, (
                "An error occurred while closing the opportunity."
            )
