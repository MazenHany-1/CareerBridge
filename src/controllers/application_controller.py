
from flask import render_template, session, flash, redirect, url_for
from sqlalchemy.exc import SQLAlchemyError

from src.extensions import db
from src.models.application import Application
from src.models.opportunity import Opportunity
from src.models.employer_profile import EmployerProfile
from src.models.notification import Notification
from src.models.enums import (
    ApplicationStatus,
    NotificationType,
    VerificationStatus,
    UserRole
)


class ApplicationController:

    @staticmethod
    def my_applications():

        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        if session.get("role") != UserRole.STUDENT.value:
            flash("You are not authorized to access this page.", "error")
            return redirect(url_for("auth.login"))

        applications = (
            Application.query
            .join(Application.student)
            .filter(Application.student.has(user_id=user_id))
            .order_by(Application.submitted_at.desc())
            .all()
        )

        return render_template(
            "student/my_applications.html",
            applications=applications
        )

    @staticmethod
    def applicants():

        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        if session.get("role") != UserRole.EMPLOYER.value:
            flash("You are not authorized to access this page.", "error")
            return redirect(url_for("auth.login"))

        company = EmployerProfile.query.filter_by(
            user_id=user_id
        ).first_or_404()

        if company.verification_status != VerificationStatus.APPROVED:
            flash("Your company account is awaiting approval.", "error")
            return redirect(url_for("employer.dashboard"))

        applications = (
            Application.query
            .join(Opportunity)
            .filter(Opportunity.company_id == company.company_id)
            .order_by(Application.submitted_at.desc())
            .all()
        )

        return render_template(
            "employer/applicants.html",
            applications=applications
        )

    @staticmethod
    def update_application(application_id, decision):

        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        if session.get("role") != UserRole.EMPLOYER.value:
            flash("You are not authorized to perform this action.", "error")
            return redirect(url_for("auth.login"))

        company = EmployerProfile.query.filter_by(
            user_id=user_id
        ).first_or_404()

        if company.verification_status != VerificationStatus.APPROVED:
            flash("Your company account is awaiting approval.", "error")
            return redirect(url_for("employer.dashboard"))

        application = (
            Application.query
            .join(Opportunity)
            .filter(
                Application.application_id == application_id,
                Opportunity.company_id == company.company_id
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
