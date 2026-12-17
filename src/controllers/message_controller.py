
from flask import render_template, request, session, redirect, url_for, flash
from src.extensions import db
from src.models.message import Message
from src.models.application import Application
from src.models.user import User


class MessageController:

    @staticmethod
    def messages():
        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        conversations = (
            db.session.query(Message)
            .filter(
                (Message.sender_user_id == user_id) |
                (Message.receiver_user_id == user_id)
            )
            .order_by(Message.sent_at.desc())
            .all()
        )

        return render_template(
            "employer/message.html",
            messages=conversations
        )

    @staticmethod
    def send_message(application_id):
        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        application = db.session.get(Application, application_id)

        if not application:
            flash("Application not found.", "error")
            return redirect(url_for("employer.dashboard"))

        employer = User.query.get(user_id)

        if not employer or not employer.employer_profile:
            flash("Employer profile not found.", "error")
            return redirect(url_for("employer.dashboard"))

        if application.opportunity.company_id != employer.employer_profile.company_id:
            flash("You are not authorized to message this applicant.", "error")
            return redirect(url_for("employer.dashboard"))

        content = request.form.get("content", "").strip()

        if not content:
            flash("Message cannot be empty.", "error")
            return redirect(url_for("message.conversation", application_id=application_id))

        new_message = Message(
            application_id=application_id,
            sender_user_id=user_id,
            receiver_user_id=application.student.user_id,
            content=content
        )

        db.session.add(new_message)
        db.session.commit()

        flash("Message sent successfully.", "success")
        return redirect(url_for("message.conversation", application_id=application_id))

    @staticmethod
    def get_conversation(application_id):
        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        application = db.session.get(Application, application_id)

        if not application:
            flash("Application not found.", "error")
            return redirect(url_for("employer.dashboard"))

        employer = User.query.get(user_id)

        if not employer or not employer.employer_profile:
            flash("Employer profile not found.", "error")
            return redirect(url_for("employer.dashboard"))

        if application.opportunity.company_id != employer.employer_profile.company_id:
            flash("You are not authorized to view this conversation.", "error")
            return redirect(url_for("employer.dashboard"))

        conversation = (
            Message.query
            .filter_by(application_id=application_id)
            .order_by(Message.sent_at.asc())
            .all()
        )

        return render_template(
            "employer/message.html",
            messages=conversation,
            application=application
        )
