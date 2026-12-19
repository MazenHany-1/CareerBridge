
from datetime import datetime

from flask import (
    render_template,
    request,
    session,
    flash,
    redirect,
    url_for
)

from sqlalchemy.exc import SQLAlchemyError

from src.models.message import Message
from src.models.notification import Notification
from src.models.enums import UserRole, NotificationType

from src.repositories.message_repository import MessageRepository


class MessageController:

    @staticmethod
    def get_application(application_id, user_id, role):

        application = MessageRepository.get_application_by_id(
            application_id
        )

        if role == UserRole.STUDENT.value:
            if application.student.user_id != user_id:
                return None

        elif role == UserRole.EMPLOYER.value:
            company = MessageRepository.get_employer_by_user_id(
                user_id
            )

            if (
                not company
                or application.opportunity.company_id != company.company_id
            ):
                return None

        else:
            return None

        return application

    @staticmethod
    def messages():

        user_id = session.get("user_id")
        role = session.get("role")

        if not user_id:
            return redirect(url_for("auth.login"))

        if role == UserRole.STUDENT.value:

            applications = (
                MessageRepository.get_applications_by_student_user_id(
                    user_id
                )
            )

        elif role == UserRole.EMPLOYER.value:

            company = MessageRepository.get_employer_by_user_id(
                user_id
            )

            if not company:
                flash("Company profile not found.", "error")
                return redirect(url_for("auth.login"))

            applications = (
                MessageRepository.get_applications_by_company_id(
                    company.company_id
                )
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
            role=role
        )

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

        if not application:
            flash(
                "You are not authorized to view this conversation.",
                "error"
            )
            return redirect(url_for("message.messages"))

        messages = MessageRepository.get_messages_by_application_id(
            application_id
        )

        try:
            unread_messages = MessageRepository.get_unread_messages(
                application_id,
                user_id
            )

            for message in unread_messages:
                message.read_at = datetime.utcnow()

            if unread_messages:
                MessageRepository.commit()

        except SQLAlchemyError:
            MessageRepository.rollback()

        return render_template(
            "employer/message.html",
            applications=[application],
            application=application,
            messages=messages,
            role=role,
            user_id=user_id
        )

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

        if not application:
            flash(
                "You are not authorized to send this message.",
                "error"
            )
            return redirect(url_for("message.messages"))

        content = request.form.get("content", "").strip()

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
            receiver_id = application.opportunity.company.user_id

        elif role == UserRole.EMPLOYER.value:
            receiver_id = application.student.user_id

        else:
            flash(
                "You are not authorized to send messages.",
                "error"
            )
            return redirect(url_for("auth.login"))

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

            MessageRepository.add_message(new_message)
            MessageRepository.add_notification(notification)
            MessageRepository.commit()

            flash("Message sent successfully!", "success")

        except SQLAlchemyError:
            MessageRepository.rollback()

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
