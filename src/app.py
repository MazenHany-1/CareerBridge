
from flask_wtf.csrf import CSRFProtect
from flask import Flask, redirect, url_for, session
from sqlalchemy import text

from src.config import Config
from src.extensions import db

# Import models so SQLAlchemy registers all relationships
from src.models.user import User
from src.models.student_profile import StudentProfile
from src.models.employer_profile import EmployerProfile
from src.models.cv import CV
from src.models.skill import Skill
from src.models.student_skill import StudentSkill
from src.models.opportunity_skill import OpportunitySkill
from src.models.category import Category
from src.models.opportunity import Opportunity
from src.models.application import Application
from src.models.message import Message
from src.models.notification import Notification

# Import Blueprints
from src.views.auth_views import auth_bp
from src.views.student_views import student_bp
from src.views.cv_views import cv_bp
from src.views.opportunity_views import opportunity_bp
from src.views.application_views import application_bp
from src.views.employer_views import employer_bp
from src.views.message_views import message_bp
from src.views.notification_views import notification_bp
from src.views.admin_views import admin_bp


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)

    # CSRF Protection
    csrf = CSRFProtect()
    csrf.init_app(app)

    # Database Initialization
    db.init_app(app)

    # Register Blueprints
    blueprints = [
        auth_bp,
        student_bp,
        cv_bp,
        opportunity_bp,
        application_bp,
        employer_bp,
        message_bp,
        notification_bp,
        admin_bp,
    ]

    for blueprint in blueprints:
        app.register_blueprint(blueprint)

    # Inject unread notification count into templates
    @app.context_processor
    def inject_unread_notifications():
        user_id = session.get("user_id")
        role = session.get("role")

        unread_count = 0

        if user_id and role in ("STUDENT", "EMPLOYER"):
            try:
                unread_count = Notification.query.filter_by(
                    user_id=user_id,
                    read_at=None
                ).count()
            except Exception:
                app.logger.exception(
                    "Failed to retrieve unread notifications"
                )
                db.session.rollback()

        return {
            "unread_notifications_count": unread_count
        }

    # Home Route
    @app.route("/")
    def home():
        if "user_id" not in session:
            return redirect(url_for("auth.login"))

        role = session.get("role")

        if role == "STUDENT":
            return redirect(url_for("student.dashboard"))

        elif role == "EMPLOYER":
            return redirect(url_for("employer.dashboard"))

        elif role == "ADMIN":
            return redirect(url_for("admin.dashboard"))

        session.clear()
        return redirect(url_for("auth.login"))

    # Database Connection Check
    @app.route("/db-check")
    def db_check():
        try:
            db.session.execute(text("SELECT 1"))
            return "MySQL database connection successful!"

        except Exception:
            app.logger.exception("Database connection failed")
            db.session.rollback()
            return "Database connection failed", 500

    return app


app = create_app()


if __name__ == "__main__":
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False
    )
