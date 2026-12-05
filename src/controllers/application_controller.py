from flask import render_template, session, flash, redirect, url_for
from sqlalchemy.exc import SQLAlchemyError

from src.extensions import db
from src.models.application import Application
from src.models.opportunity import Opportunity
from src.models.employer_profile import EmployerProfile
from src.models.student_profile import StudentProfile
from src.models.category import Category
from src.models.cv import CV
from src.models.notification import Notification
from src.models.enums import (
    ApplicationStatus,
    NotificationType,
    VerificationStatus,
    UserRole,
    OpportunityStatus,
    OpportunityType
)


class ApplicationController:

    @staticmethod
    def opportunity_search(keyword=None, opp_type=None,
                           category_id=None, location=None):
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
                query = query.filter(
                    Opportunity.type == OpportunityType[opp_type.upper()]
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

        opportunities = query.order_by(Opportunity.deadline).all()

        return render_template(
            "opportunity_search.html",
            opportunities=opportunities,
            categories=Category.query.all()
        )

    @staticmethod
    def opportunity_details(student_id, opportunity_id):
        opportunity = db.session.get(Opportunity, opportunity_id)

        if opportunity is None:
            return render_template(
                "opportunity_details.html",
                opportunity=None
            ), 404

        return render_template(
            "opportunity_details.html",
            opportunity=opportunity,
            already_applied=Application.exists(
                student_id, opportunity_id
            )
        )

    @staticmethod
    def submit_application(student_id, opportunity_id, cover_letter=None):
        opportunity = db.session.get(Opportunity, opportunity_id)

        if opportunity is None:
            return False, "Opportunity not found."

        cv = CV.query.filter_by(student_id=student_id).first()

        error = Application.validate_application(
            student_id, opportunity, cv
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
            return False, "Could not submit application. Please try again."

    @staticmethod
    def my_applications(student_id=None):
        if student_id is None:
            user_id = session.get("user_id")

            if not user_id:
                return redirect(url_for("auth.login"))

            if session.get("role") != UserRole.STUDENT.value:
                flash("You are not authorized to access this page.", "error")
                return redirect(url_for("auth.login"))

            student = StudentProfile.query.filter_by(
                user_id=user_id
            ).first()

            if student is None:
                return "Student profile not found.", 404

            student_id = student.student_id

        return render_template(
            "my_applications.html",
            applications=Application.get_by_student(student_id)
        )

    @staticmethod
    def withdraw_application(student_id, application_id):
        application = db.session.get(Application, application_id)

        if (
            application is None
            or application.student_id != student_id
        ):
            return False, "Application not found."

        if not application.can_withdraw():
            return False, "This application can no longer be withdrawn."

        try:
            application.withdraw_application()
            db.session.commit()
            return True, "Application withdrawn."

        except Exception:
            db.session.rollback()
            return False, "Could not withdraw application."

    @staticmethod
    def applicants(company_id=None):
        if company_id is None:
            user_id = session.get("user_id")

            if not user_id:
                return redirect(url_for("auth.login"))

            if session.get("role") != UserRole.EMPLOYER.value:
                flash("You are not authorized to access this page.", "error")
                return redirect(url_for("auth.login"))

            company = EmployerProfile.query.filter_by(
                user_id=user_id
            ).first_or_404()

            company_id = company.company_id
        else:
            company = db.session.get(EmployerProfile, company_id)
            if company is None:
                return "Company account was not found.", 404

        if company.verification_status != VerificationStatus.APPROVED:
            flash("Your company account is awaiting approval.", "error")
            return redirect(url_for("employer.dashboard"))

        applications = (
            Application.query
            .join(Opportunity)
            .filter(Opportunity.company_id == company_id)
            .order_by(Application.submitted_at.desc())
            .all()
        )

        return render_template(
            "employer/applicants.html",
            applications=applications
        )

    @staticmethod
    def update_application(application_id, decision, company_id=None):
        if company_id is None:
            user_id = session.get("user_id")

            if not user_id:
                return redirect(url_for("auth.login"))

            if session.get("role") != UserRole.EMPLOYER.value:
                flash("You are not authorized to perform this action.", "error")
                return redirect(url_for("auth.login"))

            company = EmployerProfile.query.filter_by(
                user_id=user_id
            ).first_or_404()

            company_id = company.company_id
        else:
            company = db.session.get(EmployerProfile, company_id)
            if company is None:
                return "Company account was not found.", 404

        if company.verification_status != VerificationStatus.APPROVED:
            flash("Your company account is awaiting approval.", "error")
            return redirect(url_for("employer.dashboard"))

        application = (
            Application.query
            .join(Opportunity)
            .filter(
                Application.application_id == application_id,
                Opportunity.company_id == company_id
            )
            .first_or_404()
        )

        if application.status not in [
            ApplicationStatus.SUBMITTED,
            ApplicationStatus.UNDER_REVIEW
        ]:
            flash("This application has already been reviewed.", "error")
            return redirect(url_for("employer.applicants"))

        if decision == "accept":
            new_status = ApplicationStatus.ACCEPTED
            message = "Your application has been accepted!"
        elif decision == "reject":
            new_status = ApplicationStatus.REJECTED
            message = "Your application has been rejected."
        else:
            flash("Invalid application decision.", "error")
            return redirect(url_for("employer.applicants"))

        try:
            application.status = new_status

            notification = Notification(
                user_id=application.student.user_id,
                message=message,
                notification_type=NotificationType.APPLICATION_UPDATE
            )

            db.session.add(notification)
            db.session.commit()
            flash("Application updated successfully!", "success")

        except SQLAlchemyError:
            db.session.rollback()
            flash("An error occurred while updating the application.", "error")

        return redirect(url_for("employer.applicants"))
