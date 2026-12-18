
import os
import traceback
from datetime import date

from flask import (
    render_template,
    session,
    flash,
    redirect,
    url_for,
    send_file,
    abort,
)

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

from src.controllers.cv_controller import (
    CVController,
    resolve_cv_path,
)


class ApplicationController:

    # STUDENT: APPLY TO OPPORTUNITY

    @staticmethod
    def apply_to_opportunity(opportunity_id):
        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        if session.get("role") != UserRole.STUDENT.value:
            flash("Only students can apply for opportunities.", "error")
            return redirect(url_for("auth.login"))

        student = StudentProfile.query.filter_by(
            user_id=user_id
        ).first()

        if not student:
            flash("Student profile not found.", "error")
            return redirect(url_for("opportunity.search"))

        opportunity = db.session.get(Opportunity, opportunity_id)

        if not opportunity:
            abort(404)

        if opportunity.status != OpportunityStatus.OPEN:
            flash("This opportunity is closed.", "error")
            return redirect(
                url_for("opportunity.details", opportunity_id=opportunity_id)
            )

        if opportunity.deadline and opportunity.deadline < date.today():
            flash("The application deadline has passed.", "error")
            return redirect(
                url_for("opportunity.details", opportunity_id=opportunity_id)
            )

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
                cv_id=student.cv.cv_id,
                status=ApplicationStatus.SUBMITTED,
                cover_letter=""
            )

            db.session.add(application)
            db.session.commit()

            flash(
                "Your application was submitted successfully!",
                "success"
            )

        except IntegrityError:
            print("\n========== APPLICATION INTEGRITY ERROR ==========")
            traceback.print_exc()
            db.session.rollback()
            flash(
                "You have already applied for this opportunity.",
                "error"
            )

        except SQLAlchemyError:
            print("\n========== APPLICATION DATABASE ERROR ==========")
            traceback.print_exc()
            db.session.rollback()
            flash(
                "An error occurred while submitting your application.",
                "error"
            )

        return redirect(url_for("application.my_applications"))

    # STUDENT: MY APPLICATIONS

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

    # STUDENT: WITHDRAW APPLICATION

    @staticmethod
    def withdraw_application(application_id):
        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        if session.get("role") != UserRole.STUDENT.value:
            flash("Only students can withdraw applications.", "error")
            return redirect(url_for("auth.login"))

        student = StudentProfile.query.filter_by(
            user_id=user_id
        ).first()

        if not student:
            flash("Student profile not found.", "error")
            return redirect(url_for("application.my_applications"))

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
            flash(
                "An error occurred while withdrawing the application.",
                "error"
            )

        return redirect(url_for("application.my_applications"))

    # EMPLOYER: VIEW APPLICANTS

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

        cvs = {
            application.student.student_id:
                CVController.get_cv(application.student.student_id)
            for application in applications
        }

        return render_template(
            "employer/applicants.html",
            applications=applications,
            cvs=cvs
        )

    # EMPLOYER: ACCEPT / REJECT APPLICATION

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
            flash(
                "An error occurred while updating the application.",
                "error"
            )

        return redirect(url_for("application.applicants"))

    # EMPLOYER: VIEW / DOWNLOAD STUDENT CV

    @staticmethod
    def application_cv(application_id, as_attachment=False):
        user_id = session.get("user_id")

        if not user_id or session.get("role") != UserRole.EMPLOYER.value:
            abort(403)

        company = EmployerProfile.query.filter_by(
            user_id=user_id
        ).first_or_404()

        if company.verification_status != VerificationStatus.APPROVED:
            abort(403)

        application = (
            Application.query
            .join(Opportunity)
            .filter(
                Application.application_id == application_id,
                Opportunity.company_id == company.company_id
            )
            .first_or_404()
        )

        student_id = application.student.student_id
        cv = CVController.get_cv(student_id)

        if cv is None:
            abort(404)

        file_path = resolve_cv_path(cv.file_path)

        if not file_path or not os.path.isfile(file_path):
            abort(404)

        extension = os.path.splitext(file_path)[1].lower()

        if extension not in (".pdf", ".docx"):
            abort(404)

        if extension != f".{cv.file_type.lower()}":
            abort(404)

        if extension == ".pdf":
            mimetype = "application/pdf"
        else:
            mimetype = (
                "application/vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            )

        return send_file(
            file_path,
            mimetype=mimetype,
            as_attachment=as_attachment,
            download_name=cv.file_name,
            conditional=True
        )
