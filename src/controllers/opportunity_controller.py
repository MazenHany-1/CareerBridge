
from datetime import date
from flask import (
    render_template, request, session,
    flash, redirect, url_for
)
from sqlalchemy.exc import SQLAlchemyError

from src.extensions import db
from src.models.opportunity import Opportunity
from src.models.employer_profile import EmployerProfile
from src.models.category import Category
from src.models.enums import OpportunityType


class OpportunityController:

    @staticmethod
    def search():
        return render_template("student/opportunity_search.html")

    @staticmethod
    def details(opportunity_id):
        return render_template(
            "student/opportunity_details.html",
            opportunity_id=opportunity_id
        )

    
@staticmethod
def manage():

    user_id = session.get("user_id")

    if not user_id:
        return redirect(url_for("auth.login"))

    company = EmployerProfile.query.filter_by(
        user_id=user_id
    ).first_or_404()

    if company.verification_status.name != "APPROVED":
        flash("Your company account is awaiting approval.", "error")
        return redirect(url_for("employer.dashboard"))

    categories = Category.query.order_by(
        Category.category_name
    ).all()

    if request.method == "POST":

        title = request.form.get("title", "").strip()
        description = request.form.get("description", "").strip()
        requirements = request.form.get("requirements", "").strip()
        location = request.form.get("location", "").strip()
        duration = request.form.get("duration", "").strip()
        category_id = request.form.get("category_id")
        opportunity_type = request.form.get("type")
        deadline = request.form.get("deadline")

        if not title or not category_id or not opportunity_type:
            flash("Please fill in all required fields.", "error")
            return redirect(url_for("employer.opportunities"))

        if len(title) > 150 or len(location) > 100 or len(duration) > 50:
            flash("Some fields exceed the allowed character limit.", "error")
            return redirect(url_for("employer.opportunities"))

        try:
            category_id = int(category_id)
            category = db.session.get(Category, category_id)

            if not category:
                flash("Invalid category.", "error")
                return redirect(url_for("employer.opportunities"))

            if opportunity_type not in ["JOB", "INTERNSHIP"]:
                flash("Invalid opportunity type.", "error")
                return redirect(url_for("employer.opportunities"))

            deadline_date = date.fromisoformat(deadline) if deadline else None

            if deadline_date and deadline_date < date.today():
                flash("Deadline cannot be in the past.", "error")
                return redirect(url_for("employer.opportunities"))

            new_opportunity = Opportunity(
                company_id=company.company_id,
                category_id=category.category_id,
                title=title,
                description=description or None,
                requirements=requirements or None,
                location=location or None,
                duration=duration or None,
                type=OpportunityType[opportunity_type],
                deadline=deadline_date
            )

            db.session.add(new_opportunity)
            db.session.commit()

            flash("Opportunity created successfully!", "success")

        except ValueError:
            db.session.rollback()
            flash("Please enter valid opportunity information.", "error")

        except SQLAlchemyError:
            db.session.rollback()
            flash("An error occurred while creating the opportunity.", "error")

        return redirect(url_for("employer.opportunities"))

    opportunities = Opportunity.query.filter_by(
        company_id=company.company_id
    ).order_by(
        Opportunity.created_at.desc()
    ).all()

    return render_template(
        "employer/opportunity_management.html",
        categories=categories,
        opportunities=opportunities
    )
