
from datetime import datetime

from flask import (
    render_template,
    request,
    session,
    flash,
    redirect,
    url_for,
)

from src.extensions import db
from src.models.opportunity import Opportunity
from src.models.employer_profile import EmployerProfile
from src.models.enums import OpportunityType, OpportunityStatus


class OpportunityController:

    @staticmethod
    def _get_company():
        user_id = session.get("user_id")

        if not user_id:
            return None

        return EmployerProfile.query.filter_by(
            user_id=user_id
        ).first()

    @staticmethod
    def search():
        return render_template("student/opportunity_search.html")

    @staticmethod
    def details(opportunity_id):
        opportunity = Opportunity.query.get_or_404(opportunity_id)

        return render_template(
            "student/opportunity_details.html",
            opportunity=opportunity,
            opportunity_id=opportunity_id
        )

    @staticmethod
    def manage():
        company = OpportunityController._get_company()

        if not company:
            flash("Company profile not found.", "error")
            return redirect(url_for("auth.login"))

        opportunities = Opportunity.query.filter_by(
            company_id=company.company_id
        ).order_by(Opportunity.created_at.desc()).all()

        return render_template(
            "employer/opportunity_management.html",
            opportunities=opportunities
        )

    @staticmethod
    def _save_opportunity(opportunity_type, opportunity_id=None):
        company = OpportunityController._get_company()

        if not company:
            flash("Please log in as an employer.", "error")
            return redirect(url_for("auth.login"))

        opportunity = None

        # Check ownership and opportunity type when editing
        if opportunity_id is not None:
            opportunity = Opportunity.query.filter_by(
                opportunity_id=opportunity_id,
                company_id=company.company_id,
                type=opportunity_type
            ).first()

            if not opportunity:
                flash("Opportunity not found.", "error")
                return redirect(url_for("employer.opportunities"))

            if opportunity.status == OpportunityStatus.CLOSED:
                flash("Closed opportunities cannot be edited.", "error")
                return redirect(url_for("employer.opportunities"))

        if request.method == "POST":

            title = request.form.get("title", "").strip()
            description = request.form.get("description", "").strip()
            requirements = request.form.get("requirements", "").strip()
            location = request.form.get("location", "").strip()
            category_id = request.form.get("category_id", "").strip()
            duration = request.form.get("duration", "").strip()
            deadline_text = request.form.get("deadline", "").strip()

            if not title:
                flash("Opportunity title is required.", "error")

            elif len(title) > 150:
                flash("Title must not exceed 150 characters.", "error")

            elif not category_id.isdigit():
                flash("Please enter a valid category ID.", "error")

            elif (
                opportunity_type == OpportunityType.INTERNSHIP
                and not duration
            ):
                flash("Internship duration is required.", "error")

            else:
                try:
                    deadline = (
                        datetime.strptime(deadline_text, "%Y-%m-%d").date()
                        if deadline_text else None
                    )

                    if opportunity is None:
                        opportunity = Opportunity(
                            company_id=company.company_id,
                            status=OpportunityStatus.OPEN
                        )

                    opportunity.title = title
                    opportunity.description = description or None
                    opportunity.requirements = requirements or None
                    opportunity.location = location or None
                    opportunity.category_id = int(category_id)
                    opportunity.type = opportunity_type
                    opportunity.deadline = deadline

                    if opportunity_type == OpportunityType.INTERNSHIP:
                        opportunity.duration = duration
                    else:
                        opportunity.duration = None

                    db.session.add(opportunity)
                    db.session.commit()

                    flash(
                        "Opportunity saved successfully!",
                        "success"
                    )

                    return redirect(url_for("employer.opportunities"))

                except ValueError:
                    db.session.rollback()
                    flash("Please enter a valid deadline.", "error")

                except Exception:
                    db.session.rollback()
                    flash("Could not save the opportunity.", "error")

        return render_template(
            "employer/opportunity_form.html",
            opportunity=opportunity,
            opportunity_type=opportunity_type.name.lower()
        )

    # JOB FUNCTIONS

    @staticmethod
    def create_job():
        return OpportunityController._save_opportunity(
            OpportunityType.JOB
        )

    @staticmethod
    def update_job(opportunity_id):
        return OpportunityController._save_opportunity(
            OpportunityType.JOB,
            opportunity_id
        )

    @staticmethod
    def close_job(opportunity_id):
        return OpportunityController._close_opportunity(
            opportunity_id,
            OpportunityType.JOB
        )

    # INTERNSHIP FUNCTIONS

    @staticmethod
    def create_internship():
        return OpportunityController._save_opportunity(
            OpportunityType.INTERNSHIP
        )

    @staticmethod
    def update_internship(opportunity_id):
        return OpportunityController._save_opportunity(
            OpportunityType.INTERNSHIP,
            opportunity_id
        )

    @staticmethod
    def close_internship(opportunity_id):
        return OpportunityController._close_opportunity(
            opportunity_id,
            OpportunityType.INTERNSHIP
        )

    # CLOSE OPPORTUNITY

    @staticmethod
    def _close_opportunity(opportunity_id, expected_type):
        company = OpportunityController._get_company()

        if not company:
            flash("Please log in as an employer.", "error")
            return redirect(url_for("auth.login"))

        opportunity = Opportunity.query.filter_by(
            opportunity_id=opportunity_id,
            company_id=company.company_id,
            type=expected_type
        ).first()

        if not opportunity:
            flash("Opportunity not found.", "error")
            return redirect(url_for("employer.opportunities"))

        if opportunity.status == OpportunityStatus.CLOSED:
            flash("Opportunity is already closed.", "error")
            return redirect(url_for("employer.opportunities"))

        try:
            opportunity.status = OpportunityStatus.CLOSED
            db.session.commit()

            flash("Opportunity closed successfully.", "success")

        except Exception:
            db.session.rollback()
            flash("Could not close the opportunity.", "error")

        return redirect(url_for("employer.opportunities"))
