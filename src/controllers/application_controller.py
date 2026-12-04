from flask import render_template

from src.extensions import db
from src.models.application import Application
from src.models.category import Category
from src.models.cv import CV
from src.models.opportunity import Opportunity


class ApplicationController:

    

    @staticmethod
    def opportunity_search(keyword=None, opp_type=None, category_id=None, location=None):
        query = Opportunity.query.filter_by(status="Open")
        if keyword:
            like = f"%{keyword}%"
            query = query.filter(
                db.or_(Opportunity.title.like(like), Opportunity.description.like(like))
            )
        if opp_type:
            query = query.filter(Opportunity.type == opp_type)
        if category_id:
            query = query.filter(Opportunity.category_id == category_id)
        if location:
            query = query.filter(Opportunity.location.like(f"%{location}%"))
        opportunities = query.order_by(Opportunity.deadline).all()
        return render_template(
            "student/opportunity_search.html",
            opportunities=opportunities,
            categories=Category.query.all(),
        )

    @staticmethod
    def opportunity_details(student_id, opportunity_id):
        opportunity = db.session.get(Opportunity, opportunity_id)
        if opportunity is None:
            return render_template(
                "student/opportunity_details.html", opportunity=None
            ), 404
        return render_template(
            "student/opportunity_details.html",
            opportunity=opportunity,
            already_applied=Application.exists(student_id, opportunity_id),
        )

    @staticmethod
    def submit_application(student_id, opportunity_id, cover_letter=None):
        """Returns (success, message)."""
        opportunity = db.session.get(Opportunity, opportunity_id)
        if opportunity is None:
            return False, "Opportunity not found."

        cv = (CV.query.filter_by(student_id=student_id)
              .order_by(CV.cv_id.desc()).first())

        error = Application.validate_application(student_id, opportunity, cv)
        if error:
            return False, error

        Application.submit_application(student_id, opportunity_id, cv.cv_id, cover_letter)
        return True, "Application submitted successfully."

    @staticmethod
    def my_applications(student_id):
        return render_template(
            "student/my_applications.html",
            applications=Application.get_by_student(student_id),
        )

    @staticmethod
    def withdraw_application(student_id, application_id):
        """Returns (success, message)."""
        application = db.session.get(Application, application_id)
        if application is None or application.student_id != student_id:
            return False, "Application not found."
        if not application.can_withdraw():
            return False, "This application can no longer be withdrawn."
        application.withdraw_application()
        return True, "Application withdrawn."

    
    @staticmethod
    def applicants():
        return render_template("employer/applicants.html")