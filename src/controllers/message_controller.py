
from datetime import datetime

from flask import (
    render_template,
    request,
    session,
    flash,
    redirect,
    url_for,
)

from sqlalchemy.exc import SQLAlchemyError

from src.extensions import db
from src.models.message import Message
from src.models.application import Application
from src.models.employer_profile import EmployerProfile
from src.models.notification import Notification
from src.models.enums import UserRole, NotificationType


class MessageController:

    # CHECK ACCESS TO APPLICATION CONVERSATION

    @staticmethod
    def get_application(application_id, user_id, role):

        application = Application.query.filter_by(
            application_id=application_id
        ).first()

        if application is None:
            return None

        if role == UserRole.STUDENT.value:

            student = application.student

            if student is None or student.user_id != user_id:
                return None

        elif role == UserRole.EMPLOYER.value:

            company = EmployerProfile.query.filter_by(
                user_id=user_id
            ).first()

            if company is None:
                return None

            if (
                company.verification_status is None
                or company.verification_status.name != "APPROVED"
            ):
                return None

            opportunity = application.opportunity

            if (
                opportunity is None
                or opportunity.company_id != company.company_id
            ):
                return None

        else:
            return None

        return application

    # VIEW USER CONVERSATIONS

    @staticmethod
    def messages():

        user_id = session.get("user_id")
        role = session.get("role")

        if not user_id:
            return redirect(url_for("auth.login"))

        if role == UserRole.STUDENT.value:

            applications = (
                Application.query
                .join(Application.student)
                .filter_by(user_id=user_id)
                .order_by(Application.submitted_at.desc())
                .all()
            )

        elif role == UserRole.EMPLOYER.value:

            company = EmployerProfile.query.filter_by(
                user_id=user_id
            ).first()

            if company is None:
                flash("Company profile not found.", "error")
                return redirect(url_for("auth.login"))

            if (
                company.verification_status is None
                or company.verification_status.name != "APPROVED"
            ):
                flash(
                    "Your company account is awaiting approval.",
                    "error"
                )
                return redirect(url_for("employer.dashboard"))

            applications = (
                Application.query
                .join(Application.opportunity)
                .filter_by(company_id=company.company_id)
                .order_by(Application.submitted_at.desc())
                .all()
            )

        else:

            flash(
                "You are not authorized to access messages.",
                "error"
            )
            return redirect(url_for("auth.login"))

        return render_template(
            "employer/message.html",
            applications=applications,
            role=role,
            user_id=user_id
        )

    # VIEW CONVERSATION

    @staticmethod
    def conversation(application_id):

        user_id = session.get("user_id")
        role = session.get("role")

        if not user_id:
            return redirect(url_for("auth.login"))

        application = MessageController.get_application(
            application_id,
            user_id,
            role
        )

        if application is None:
            flash(
                "You are not authorized to view this conversation.",
                "error"
            )
            return redirect(url_for("message.messages"))

        try:

            messages = (
                Message.query
                .filter_by(application_id=application_id)
                .order_by(Message.sent_at.asc())
                .all()
            )

            unread_messages = Message.query.filter_by(
                application_id=application_id,
                receiver_user_id=user_id,
                read_at=None
            ).all()

            for message in unread_messages:
                message.read_at = datetime.utcnow()

            if unread_messages:
                db.session.commit()

        except SQLAlchemyError:

            db.session.rollback()

            flash(
                "Could not load the conversation. Please try again.",
                "error"
            )

            return redirect(url_for("message.messages"))

        return render_template(
            "employer/message.html",
            applications=[application],
            application=application,
            messages=messages,
            role=role,
            user_id=user_id
        )

    # SEND MESSAGE

    @staticmethod
    def send_message(application_id):

        user_id = session.get("user_id")
        role = session.get("role")

        if not user_id:
            return redirect(url_for("auth.login"))

        application = MessageController.get_application(
            application_id,
            user_id,
            role
        )

        if application is None:
            flash(
                "You are not authorized to send this message.",
                "error"
            )
            return redirect(url_for("message.messages"))

        content = request.form.get(
            "content", ""
        ).strip()

        if not content:
            flash("Message cannot be empty.", "error")
            return redirect(
                url_for(
                    "message.conversation",
                    application_id=application_id
                )
            )

        if len(content) > 5000:
            flash(
                "Message is too long. Maximum 5000 characters.",
                "error"
            )
            return redirect(
                url_for(
                    "message.conversation",
                    application_id=application_id
                )
            )

        if role == UserRole.STUDENT.value:

            student = application.student
            opportunity = application.opportunity

            if student is None or opportunity is None:
                flash("Application information is incomplete.", "error")
                return redirect(url_for("message.messages"))

            company = EmployerProfile.query.filter_by(
                company_id=opportunity.company_id
            ).first()

            if company is None:
                flash("Company profile not found.", "error")
                return redirect(url_for("message.messages"))

            receiver_id = company.user_id

        elif role == UserRole.EMPLOYER.value:

            student = application.student

            if student is None:
                flash("Student profile not found.", "error")
                return redirect(url_for("message.messages"))

            receiver_id = student.user_id

        else:

            flash(
                "You are not authorized to send messages.",
                "error"
            )
            return redirect(url_for("auth.login"))

        if receiver_id is None or receiver_id == user_id:
            flash("Invalid message recipient.", "error")
            return redirect(
                url_for(
                    "message.conversation",
                    application_id=application_id
                )
            )

        try:

            new_message = Message(
                application_id=application_id,
                sender_user_id=user_id,
                receiver_user_id=receiver_id,
                content=content
            )

            notification = Notification(
                user_id=receiver_id,
                message="You have received a new message.",
                notification_type=NotificationType.MESSAGE
            )

            db.session.add(new_message)
            db.session.add(notification)
            db.session.commit()

            flash(
                "Message sent successfully!",
                "success"
            )

        except SQLAlchemyError:

            db.session.rollback()

            flash(
                "An error occurred while sending the message.",
                "error"
            )

        return redirect(
            url_for(
                "message.conversation",
                application_id=application_id
            )
        )

    # BACKWARD-COMPATIBLE METHOD NAME

    @staticmethod
    def get_conversation(application_id):

        return MessageController.conversation(application_id)
