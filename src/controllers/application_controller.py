
import os
from datetime import date

from flask import (
    render_template,
    session,
    current_app,
    send_file,
)

from sqlalchemy import or_

from src.extensions import db
from src.models.application import Application
from src.models.category import Category
from src.models.cv import CV
from src.models.opportunity import Opportunity
from src.models.employer_profile import EmployerProfile
from src.models.notification import Notification
from src.models.enums import (
    ApplicationStatus,
    OpportunityStatus,
    OpportunityType,
    NotificationType,
)

from src.utils.file_helpers import UPLOAD_FOLDER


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
                or_(
                    Opportunity.title.ilike(like),
                    Opportunity.description.ilike(like)
                )
            )

        if opp_type:
            try:
                opportunity_type = OpportunityType(opp_type.upper())
                query = query.filter(
                    Opportunity.type == opportunity_type
                )
            except ValueError:
                query = query.filter(False)

        if category_id:
            query = query.filter(
                Opportunity.category_id == category_id
            )

        if location:
            query = query.filter(
                Opportunity.location.ilike(f"%{location}%")
            )

        opportunities = query.order_by(
            Opportunity.deadline
        ).all()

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
                "student/opportunity_details.html",
                opportunity=None
            ), 404

        already_applied = Application.query.filter_by(
            student_id=student_id,
            opportunity_id=opportunity_id
        ).first() is not None

        return render_template(
            "student/opportunity_details.html",
            opportunity=opportunity,
            already_applied=already_applied,
        )

    @staticmethod
    def submit_application(
        student_id,
        opportunity_id,
        cover_letter=None
    ):
        opportunity = db.session.get(Opportunity, opportunity_id)

        if opportunity is None:
            return False, "Opportunity not found."

        if opportunity.status != OpportunityStatus.OPEN:
            return False, "This opportunity is closed."

        if opportunity.deadline and opportunity.deadline < date.today():
            return False, "The application deadline has passed."

        existing_application = Application.query.filter_by(
            student_id=student_id,
            opportunity_id=opportunity_id
        ).first()

        if existing_application:
            return False, "You have already applied to this opportunity."

        cv = CV.query.filter_by(student_id=student_id).first()

        if cv is None:
            return False, "Please upload your CV before applying."

        application = Application(
            student_id=student_id,
            opportunity_id=opportunity_id,
            cover_letter=cover_letter,
            status=ApplicationStatus.SUBMITTED
        )

        try:
            db.session.add(application)
            db.session.commit()

            return True, "Application submitted successfully."

        except Exception:
            db.session.rollback()
            current_app.logger.exception(
                "Application submission failed."
            )
            return False, "Something went wrong. Please try again."

    @staticmethod
    def my_applications(student_id):
        applications = Application.query.filter_by(
            student_id=student_id
        ).order_by(
            Application.submitted_at.desc()
        ).all()

        return render_template(
            "student/my_applications.html",
            applications=applications,
        )

    @staticmethod
    def withdraw_application(student_id, application_id):
        application = db.session.get(Application, application_id)

        if (
            application is None
            or application.student_id != student_id
        ):
            return False, "Application not found."

        if application.status not in (
            ApplicationStatus.SUBMITTED,
            ApplicationStatus.UNDER_REVIEW
        ):
            return False, "This application can no longer be withdrawn."

        try:
            application.status = ApplicationStatus.WITHDRAWN
            db.session.commit()

            return True, "Application withdrawn successfully."

        except Exception:
            db.session.rollback()
            current_app.logger.exception(
                "Application withdrawal failed."
            )
            return False, "Something went wrong. Please try again."


    @staticmethod
    def _get_employer():
        user_id = session.get("user_id")

        if not user_id:
            return None

        return EmployerProfile.query.filter_by(
            user_id=user_id
        ).first()

    @staticmethod
    def _get_company_application(application_id, company_id):
        return (
            Application.query
            .join(Opportunity)
            .filter(
                Application.application_id == application_id,
                Opportunity.company_id == company_id
            )
            .first()
        )

    @staticmethod
    def applicants():
        employer = ApplicationController._get_employer()

        if employer is None:
            return "Company profile not found.", 404

        applications = (
            Application.query
            .join(Opportunity)
            .filter(Opportunity.company_id == employer.company_id)
            .order_by(Application.submitted_at.desc())
            .all()
        )

        opportunities = Opportunity.query.filter_by(
            company_id=employer.company_id
        ).all()

        return render_template(
            "employer/applicants.html",
            applications=applications,
            opportunities=opportunities
        )

    @staticmethod
    def get_opportunity_applications(opportunity_id):
        employer = ApplicationController._get_employer()

        if employer is None:
            return "Company profile not found.", 404

        opportunity = Opportunity.query.filter_by(
            opportunity_id=opportunity_id,
            company_id=employer.company_id
        ).first()

        if opportunity is None:
            return "Opportunity not found.", 404

        applications = Application.query.filter_by(
            opportunity_id=opportunity_id
        ).order_by(
            Application.submitted_at.desc()
        ).all()

        return render_template(
            "employer/applicants.html",
            applications=applications,
            opportunities=[opportunity]
        )

    @staticmethod
    def get_applicant_cv(application_id):
        employer = ApplicationController._get_employer()

        if employer is None:
            return "Company profile not found.", 404

        application = ApplicationController._get_company_application(
            application_id,
            employer.company_id
        )

        if application is None:
            return "Application not found.", 404

        cv = application.student.cv

        if cv is None:
            return "Applicant CV not found.", 404

        upload_folder = os.path.realpath(
            current_app.config.get("UPLOAD_FOLDER", UPLOAD_FOLDER)
        )

        stored_path = cv.file_path or cv.file_name

        if not stored_path:
            return "CV file path is missing.", 404

        if os.path.isabs(stored_path):
            file_path = os.path.realpath(stored_path)
        else:
            file_path = os.path.realpath(
                os.path.join(upload_folder, stored_path)
            )

        try:
            if os.path.commonpath(
                [upload_folder, file_path]
            ) != upload_folder:
                return "Invalid CV file path.", 403
        except ValueError:
            return "Invalid CV file path.", 403

        if not os.path.isfile(file_path):
            return "CV file not found on the server.", 404

        return send_file(
            file_path,
            as_attachment=True,
            download_name=cv.file_name or os.path.basename(file_path)
        )



    @staticmethod
    def accept_application(application_id):
        employer = ApplicationController._get_employer()

        if employer is None:
            return False, "Company profile not found."

        application = ApplicationController._get_company_application(
            application_id,
            employer.company_id
        )

        if application is None:
            return False, "Application not found."

        if application.status not in (
            ApplicationStatus.SUBMITTED,
            ApplicationStatus.UNDER_REVIEW
        ):
            return False, "This application cannot be accepted."

        try:
            application.status = ApplicationStatus.ACCEPTED

            notification = Notification(
                user_id=application.student.user_id,
                message=(
                    f"Your application for "
                    f"{application.opportunity.title} has been accepted."
                ),
                notification_type=NotificationType.APPLICATION_UPDATE
            )

            db.session.add(notification)
            db.session.commit()

            return True, "Application accepted successfully."

        except Exception:
            db.session.rollback()
            current_app.logger.exception(
                "Accepting application failed."
            )
            return False, "Something went wrong. Please try again."


    @staticmethod
    def reject_application(application_id):
        employer = ApplicationController._get_employer()

        if employer is None:
            return False, "Company profile not found."

        application = ApplicationController._get_company_application(
            application_id,
            employer.company_id
        )

        if application is None:
            return False, "Application not found."

        if application.status not in (
            ApplicationStatus.SUBMITTED,
            ApplicationStatus.UNDER_REVIEW
        ):
            return False, "This application cannot be rejected."

        try:
            application.status = ApplicationStatus.REJECTED

            notification = Notification(
                user_id=application.student.user_id,
                message=(
                    f"Your application for "
                    f"{application.opportunity.title} has been rejected."
                ),
                notification_type=NotificationType.APPLICATION_UPDATE
            )

            db.session.add(notification)
            db.session.commit()

            return True, "Application rejected successfully."

        except Exception:
            db.session.rollback()
            current_app.logger.exception(
                "Rejecting application failed."
            )
            return False, "Something went wrong. Please try again."
