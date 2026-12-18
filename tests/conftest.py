
import pytest
from datetime import date, timedelta
from flask import Flask
from flask_wtf.csrf import CSRFProtect

from src.extensions import db

# Import all models so SQLAlchemy creates all tables
from src.models import (
    User,
    StudentProfile,
    EmployerProfile,
    Category,
    CV,
    Opportunity,
    Application,
    Notification,
)

from src.models.enums import (
    UserRole,
    VerificationStatus,
    OpportunityType,
    OpportunityStatus,
    ApplicationStatus,
    NotificationType,
)

from src.views.auth_views import auth_bp
from src.views.cv_views import cv_bp
from src.views.opportunity_views import opportunity_bp
from src.views.application_views import application_bp
from src.views.notification_views import notification_bp
from src.views.message_views import message_bp


@pytest.fixture
def app(tmp_path):
    app = Flask(
        __name__,
        template_folder="../src/templates"
    )

    app.config.update(
        TESTING=True,
        SECRET_KEY="test-secret",
        SQLALCHEMY_DATABASE_URI="sqlite:///:memory:",
        SQLALCHEMY_TRACK_MODIFICATIONS=False,
        UPLOAD_FOLDER=str(tmp_path / "uploads"),
        MAX_CONTENT_LENGTH=5 * 1024 * 1024,
        WTF_CSRF_ENABLED=False,
    )

    db.init_app(app)

    csrf = CSRFProtect()
    csrf.init_app(app)

    # Register all blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(cv_bp)
    app.register_blueprint(opportunity_bp)
    app.register_blueprint(application_bp)
    app.register_blueprint(notification_bp)
    app.register_blueprint(message_bp)

    # Test-only routes required by base.html
    @app.route("/")
    def home():
        return "Home"

    @app.route("/student/dashboard", endpoint="student.dashboard")
    def test_student_dashboard():
        return "Student Dashboard"

    @app.route("/employer/dashboard", endpoint="employer.dashboard")
    def test_employer_dashboard():
        return "Employer Dashboard"

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


@pytest.fixture
def client(app):
    return app.test_client()


@pytest.fixture
def student(app):
    user = User(
        name="Test Student",
        email="student@test.com",
        password_hash="test-hash",
        role=UserRole.STUDENT,
    )
    db.session.add(user)
    db.session.flush()

    profile = StudentProfile(user_id=user.user_id)
    db.session.add(profile)
    db.session.commit()

    return profile


@pytest.fixture
def company(app):
    user = User(
        name="Test Employer",
        email="employer@test.com",
        password_hash="test-hash",
        role=UserRole.EMPLOYER,
    )
    db.session.add(user)
    db.session.flush()

    profile = EmployerProfile(
        user_id=user.user_id,
        company_name="Test Company",
        verification_status=VerificationStatus.APPROVED,
    )
    db.session.add(profile)
    db.session.commit()

    return profile


@pytest.fixture
def other_company(app):
    user = User(
        name="Other Employer",
        email="other@test.com",
        password_hash="test-hash",
        role=UserRole.EMPLOYER,
    )
    db.session.add(user)
    db.session.flush()

    profile = EmployerProfile(
        user_id=user.user_id,
        company_name="Other Company",
        verification_status=VerificationStatus.APPROVED,
    )
    db.session.add(profile)
    db.session.commit()

    return profile


@pytest.fixture
def category(app):
    item = Category(
        category_name="Computer Science",
        description="Technology opportunities",
    )
    db.session.add(item)
    db.session.commit()
    return item


@pytest.fixture
def cv(student):
    student_cv = CV(
        student_id=student.student_id,
        file_name="test_cv.pdf",
        file_path="uploads/test_cv.pdf",
        file_type="pdf",
        file_size=1024,
    )
    db.session.add(student_cv)
    db.session.commit()
    return student_cv


@pytest.fixture
def opportunity(company, category):
    item = Opportunity(
        company_id=company.company_id,
        category_id=category.category_id,
        title="Python Developer",
        description="Develop Python applications",
        requirements="Python knowledge",
        location="Cairo",
        type=OpportunityType.JOB,
        deadline=date.today() + timedelta(days=30),
        status=OpportunityStatus.OPEN,
    )
    db.session.add(item)
    db.session.commit()
    return item


@pytest.fixture
def student_login(client, student):
    with client.session_transaction() as session:
        session["user_id"] = student.user_id
    return client


@pytest.fixture
def employer_login(client, company):
    with client.session_transaction() as session:
        session["user_id"] = company.user_id
    return client


@pytest.fixture
def notification(student):
    item = Notification(
        user_id=student.user_id,
        message="Your application status has been updated.",
        notification_type=NotificationType.APPLICATION_UPDATE,
    )
    db.session.add(item)
    db.session.commit()
    return item
