
from datetime import date

from flask import (
    render_template, session, flash,
    redirect, url_for, request
)
from sqlalchemy.exc import SQLAlchemyError

from src.extensions import db
from src.models.application import Application
from src.models.opportunity import Opportunity
from src.models.employer_profile import EmployerProfile
from src.models.student_profile import StudentProfile
from src.models.notification import Notification
from src.models.enums import (
    ApplicationStatus,
    NotificationType,
    OpportunityStatus
)


class ApplicationController:

    @staticmethod
    def my_applications():
        student = StudentProfile.query.filter_by(
            user_id=session["user_id"]
        ).first_or_404()

        applications = Application.query.filter_by(
            student_id=student.student_id
        ).order_by(
            Application.submitted_at.desc()
        ).all()

        return render_template(
            "student/my_applications.html",
            applications=applications
        )

    @staticmethod
    def apply(opportunity_id):
        student = StudentProfile.query.filter_by(
            user_id=session["user_id"]
        ).first_or_404()

        opportunity = Opportunity.query.filter_by(
            opportunity_id=opportunity_id,
            status=OpportunityStatus.OPEN
        ).first_or_404()

        if opportunity.deadline and opportunity.deadline < date.today():
            flash("The application deadline has passed.", "error")
            return redirect(
                url_for("student.opportunity_details",
                        opportunity_id=opportunity_id)
            )

        existing_application = Application.query.filter_by(
            student_id=student.student_id,
            opportunity_id=opportunity.opportunity_id
        ).first()

        if existing_application:
            flash("You have already applied for this opportunity.", "error")
            return redirect(
                url_for("student.opportunity_details",
                        opportunity_id=opportunity_id)
            )

        cover_letter = request.form.get("cover_letter", "").strip()

        try:
            application = Application(
                student_id=student.student_id,
                opportunity_id=opportunity.opportunity_id,
                cover_letter=cover_letter
            )

            db.session.add(application)
            db.session.commit()

            flash("Your application was submitted successfully!", "success")

        except SQLAlchemyError:
            db.session.rollback()
            flash("An error occurred while submitting your application.", "error")

        return redirect(url_for("student.my_applications"))

    @staticmethod
    def applicants():

        applications = (
            Application.query
            .join(Opportunity)
            .join(EmployerProfile)
            .filter(
                EmployerProfile.user_id == session["user_id"]
            )
            .order_by(Application.submitted_at.desc())
            .all()
        )

        return render_template(
            "employer/applicants.html",
            applications=applications
        )

    @staticmethod
    def update_application(application_id, decision):

        application = (
            Application.query
            .join(Opportunity)
            .join(EmployerProfile)
            .filter(
                Application.application_id == application_id,
                EmployerProfile.user_id == session["user_id"]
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
