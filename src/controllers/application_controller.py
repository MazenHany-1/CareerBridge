
from datetime import date

from flask import render_template, session, flash, redirect, url_for
from sqlalchemy.exc import SQLAlchemyError, IntegrityError

from src.extensions import db
from src.models.application import Application
from src.models.opportunity import Opportunity
from src.models.student_profile import StudentProfile
from src.models.employer_profile import EmployerProfile
from src.models.notification import Notification
from src.models.enums import (
    ApplicationStatus,
    NotificationType,
    VerificationStatus,
    OpportunityStatus,
    UserRole,
)


class ApplicationController:

    @staticmethod
    def apply_to_opportunity(opportunity_id):
        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        if session.get("role") != UserRole.STUDENT.value:
            flash("Only students can apply for opportunities.", "error")
            return redirect(url_for("auth.login"))

        student = StudentProfile.query.filter_by(user_id=user_id).first()

        if not student:
            flash("Student profile not found.", "error")
            return redirect(url_for("opportunity.search"))

        opportunity = db.session.get(Opportunity, opportunity_id)

        if not opportunity:
            flash("Opportunity not found.", "error")
            return redirect(url_for("opportunity.search"))

        if opportunity.status != OpportunityStatus.OPEN:
            flash("This opportunity is closed.", "error")
            return redirect(url_for("opportunity.details", opportunity_id=opportunity_id))

        if opportunity.deadline and opportunity.deadline < date.today():
            flash("The application deadline has passed.", "error")
            return redirect(url_for("opportunity.details", opportunity_id=opportunity_id))

        if not student.cv:
            flash("Please upload your CV before applying.", "error")
            return redirect(url_for("cv.manage_cv"))

        existing = Application.query.filter_by(
            student_id=student.student_id,
            opportunity_id=opportunity_id
        ).first()

        if existing:
            flash("You have already applied for this opportunity.", "error")
            return redirect(url_for("application.my_applications"))

        try:
            application = Application(
                student_id=student.student_id,
                opportunity_id=opportunity_id,
                status=ApplicationStatus.SUBMITTED,
                cover_letter=""
            )

            db.session.add(application)
            db.session.commit()
            flash("Your application was submitted successfully!", "success")

        except IntegrityError:
            db.session.rollback()
            flash("You have already applied for this opportunity.", "error")

        except SQLAlchemyError:
            db.session.rollback()
            flash("An error occurred while submitting your application.", "error")

        return redirect(url_for("application.my_applications"))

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
            .filter(StudentProfile.user_id == user_id)
            .order_by(Application.submitted_at.desc())
            .all()
        )

        return render_template(
            "student/my_applications.html",
            applications=applications
        )

    @staticmethod
    def withdraw_application(application_id):
        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        if session.get("role") != UserRole.STUDENT.value:
            flash("Only students can withdraw applications.", "error")
            return redirect(url_for("auth.login"))

        student = StudentProfile.query.filter_by(user_id=user_id).first()

        if not student:
            flash("Student profile not found.", "error")
            return redirect(url_for("auth.login"))

        application = Application.query.filter_by(
            application_id=application_id,
            student_id=student.student_id
        ).first_or_404()

        if application.status not in (
            ApplicationStatus.SUBMITTED,
            ApplicationStatus.UNDER_REVIEW
        ):
            flash("This application cannot be withdrawn.", "error")
            return redirect(url_for("application.my_applications"))

        try:
            application.status = ApplicationStatus.WITHDRAWN
            db.session.commit()
            flash("Application withdrawn successfully.", "success")

        except SQLAlchemyError:
            db.session.rollback()
            flash("An error occurred while withdrawing your application.", "error")

        return redirect(url_for("application.my_applications"))

    @staticmethod
    def applicants():
        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        if session.get("role") != UserRole.EMPLOYER.value:
            flash("You are not authorized to access this page.", "error")
            return redirect(url_for("auth.login"))

        company = EmployerProfile.query.filter_by(user_id=user_id).first_or_404()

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

        company = EmployerProfile.query.filter_by(user_id=user_id).first_or_404()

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

        if application.status not in (
            ApplicationStatus.SUBMITTED,
            ApplicationStatus.UNDER_REVIEW
        ):
            flash("This application has already been reviewed.", "error")
            return redirect(url_for("application.applicants"))

        if decision == "accept":
            new_status = ApplicationStatus.ACCEPTED
            message = "Your application has been accepted!"
        elif decision == "reject":
            new_status = ApplicationStatus.REJECTED
            message = "Your application has been rejected."
        else:
            flash("Invalid application decision.", "error")
            return redirect(url_for("application.applicants"))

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

        return redirect(url_for("application.applicants"))
