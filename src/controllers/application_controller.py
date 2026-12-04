
from flask import render_template

from src.extensions import db
from src.models.application import Application
from src.models.category import Category
from src.models.cv import CV
from src.models.opportunity import Opportunity
from src.models.enums import OpportunityStatus, OpportunityType


class ApplicationController:

    @staticmethod
    def opportunity_search(
        keyword=None,
        opp_type=None,
        category_id=None,
        location=None
    ):
        query = Opportunity.query.filter(
            Opportunity.status == OpportunityStatus.OPEN
        )

        if keyword:
            like = f"%{keyword}%"
            query = query.filter(
                db.or_(
                    Opportunity.title.like(like),
                    Opportunity.description.like(like)
                )
            )

        if opp_type:
            try:
                normalized_type = OpportunityType[opp_type.upper()]
                query = query.filter(
                    Opportunity.type == normalized_type
                )
            except KeyError:
                pass

        if category_id:
            query = query.filter(
                Opportunity.category_id == category_id
            )

        if location:
            query = query.filter(
                Opportunity.location.like(f"%{location}%")
            )

        opportunities = query.order_by(
            Opportunity.deadline
        ).all()

        return render_template(
            "opportunity_search.html",
            opportunities=opportunities,
            categories=Category.query.all()
        )

    @staticmethod
    def opportunity_details(student_id, opportunity_id):
        opportunity = db.session.get(
            Opportunity,
            opportunity_id
        )

        if opportunity is None:
            return render_template(
                "opportunity_details.html",
                opportunity=None
            ), 404

        return render_template(
            "opportunity_details.html",
            opportunity=opportunity,
            already_applied=Application.exists(
                student_id,
                opportunity_id
            )
        )

    @staticmethod
    def submit_application(
        student_id,
        opportunity_id,
        cover_letter=None
    ):
        opportunity = db.session.get(
            Opportunity,
            opportunity_id
        )

        if opportunity is None:
            return False, "Opportunity not found."

        cv = CV.query.filter_by(
            student_id=student_id
        ).first()

        error = Application.validate_application(
            student_id,
            opportunity,
            cv
        )

        if error:
            return False, error

        try:
            Application.submit_application(
                student_id,
                opportunity_id,
                cv.cv_id,
                cover_letter
            )

            db.session.commit()

            return True, "Application submitted successfully."

        except Exception:
            db.session.rollback()

            return False, (
                "Could not submit application. Please try again."
            )

    @staticmethod
    def my_applications(student_id):
        return render_template(
            "my_applications.html",
            applications=Application.get_by_student(student_id)
        )

    @staticmethod
    def withdraw_application(student_id, application_id):
        application = db.session.get(
            Application,
            application_id
        )

        if (
            application is None
            or application.student_id != student_id
        ):
            return False, "Application not found."

        if not application.can_withdraw():
            return False, (
                "This application can no longer be withdrawn."
            )

        try:
            application.withdraw_application()
            db.session.commit()

            return True, "Application withdrawn."

        except Exception:
            db.session.rollback()

            return False, "Could not withdraw application."

    @staticmethod
    def applicants():
        return render_template("employer/applicants.html")
