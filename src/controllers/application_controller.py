
import os
from datetime import date

from flask import (
    render_template,
    flash,
    redirect,
    url_for,
    send_file,
    abort,
)

from sqlalchemy.exc import SQLAlchemyError

from src.extensions import db
from src.models.application import Application
from src.models.opportunity import Opportunity
from src.models.student_profile import StudentProfile
from src.models.notification import Notification

from src.models.enums import (
    ApplicationStatus,
    NotificationType,
    OpportunityStatus,
)

from src.controllers.cv_controller import resolve_cv_path

from src.utils.auth_helpers import (
    get_current_student_id,
    get_current_company_id,
)


class ApplicationController:

    # STUDENT: APPLY TO OPPORTUNITY

    @staticmethod
    def apply_to_opportunity(opportunity_id):
        student_id = get_current_student_id()

        if student_id is None:
            flash("Please log in with a student account.", "error")
            return redirect(url_for("auth.login"))

        student = db.session.get(StudentProfile, student_id)

        if student is None:
            flash("Student profile not found.", "error")
            return redirect(url_for("opportunity.search"))

        opportunity = db.session.get(Opportunity, opportunity_id)

        if opportunity is None:
            abort(404)

        if opportunity.status != OpportunityStatus.OPEN:
            flash("This opportunity is closed.", "error")
            return redirect(
                url_for(
                    "opportunity.details",
                    opportunity_id=opportunity_id
                )
            )

        if opportunity.deadline and opportunity.deadline < date.today():
            flash("The application deadline has passed.", "error")
            return redirect(
                url_for(
                    "opportunity.details",
                    opportunity_id=opportunity_id
                )
            )

        cv = student.cv

        if cv is None:
            flash("Please upload your CV before applying.", "error")
            return redirect(url_for("cv.manage_cv"))

        existing = Application.query.filter_by(
            student_id=student_id,
            opportunity_id=opportunity_id
        ).first()

        if existing:
            flash("You have already applied for this opportunity.", "error")
            return redirect(url_for("application.my_applications"))

        try:
            application = Application(
                student_id=student_id,
                opportunity_id=opportunity_id,
                cv_id=cv.cv_id,
                status=ApplicationStatus.SUBMITTED,
                cover_letter=""
            )

            db.session.add(application)
            db.session.commit()

            flash(
                "Your application was submitted successfully!",
                "success"
            )

        except SQLAlchemyError:
            db.session.rollback()
            flash(
                "An error occurred while submitting your application.",
                "error"
            )

        return redirect(url_for("application.my_applications"))

    # STUDENT: VIEW MY APPLICATIONS

    @staticmethod
    def my_applications():
        student_id = get_current_student_id()

        if student_id is None:
            flash("Please log in with a student account.", "error")
            return redirect(url_for("auth.login"))

        applications = (
            Application.query
            .filter_by(student_id=student_id)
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
        student_id = get_current_student_id()

        if student_id is None:
            flash("Please log in with a student account.", "error")
            return redirect(url_for("auth.login"))

        application = Application.query.filter_by(
            application_id=application_id,
            student_id=student_id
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
        company_id = get_current_company_id()

        if company_id is None:
            flash(
                "Please log in with an approved company account.",
                "error"
            )
            return redirect(url_for("auth.login"))

        applications = (
            Application.query
            .join(Opportunity)
            .filter(Opportunity.company_id == company_id)
            .order_by(Application.submitted_at.desc())
            .all()
        )

        cvs = {
            application.student.student_id: application.cv
            for application in applications
        }

        opportunities = Opportunity.query.filter_by(
            company_id=company_id
        ).all()

        return render_template(
            "employer/applicants.html",
            applications=applications,
            opportunities=opportunities,
            cvs=cvs
        )

    # EMPLOYER: ACCEPT OR REJECT APPLICATION

    @staticmethod
    def update_application(application_id, decision):
        company_id = get_current_company_id()

        if company_id is None:
            flash(
                "Please log in with an approved company account.",
                "error"
            )
            return redirect(url_for("auth.login"))

        application = (
            Application.query
            .join(Opportunity)
            .filter(
                Application.application_id == application_id,
                Opportunity.company_id == company_id
            )
            .first_or_404()
        )

        if application.status not in (
            ApplicationStatus.SUBMITTED,
            ApplicationStatus.UNDER_REVIEW
        ):
            flash("This application has already been reviewed.", "error")
            return redirect("/employer/applicants")

        if decision == "accept":
            new_status = ApplicationStatus.ACCEPTED
            notification_message = (
                f"Your application for "
                f"{application.opportunity.title} has been accepted."
            )

        elif decision == "reject":
            new_status = ApplicationStatus.REJECTED
            notification_message = (
                f"Your application for "
                f"{application.opportunity.title} has been rejected."
            )

        else:
            flash("Invalid application decision.", "error")
            return redirect("/employer/applicants")

        try:
            application.status = new_status

            notification = Notification(
                user_id=application.student.user_id,
                message=notification_message,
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

        return redirect("/employer/applicants")

    # EMPLOYER: VIEW OR DOWNLOAD APPLICANT CV

    @staticmethod
    def application_cv(application_id, as_attachment=False):
        company_id = get_current_company_id()

        if company_id is None:
            abort(403)

        application = (
            Application.query
            .join(Opportunity)
            .filter(
                Application.application_id == application_id,
                Opportunity.company_id == company_id
            )
            .first_or_404()
        )

        cv = application.cv

        if cv is None:
            abort(404)

        file_path = resolve_cv_path(cv.file_path)

        if not file_path or not os.path.isfile(file_path):
            abort(404)

        extension = os.path.splitext(file_path)[1].lower()

        if extension not in (".pdf", ".docx"):
            abort(404)

        if extension != f".{cv.file_type.lower().lstrip('.')}":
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
            download_name=os.path.basename(cv.file_name),
            conditional=True
        )
