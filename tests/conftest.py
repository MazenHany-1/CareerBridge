
import pytest
from flask import Flask
from flask_wtf.csrf import CSRFProtect

from src.extensions import db
from src.models import User, StudentProfile, EmployerProfile, Category
from src.models.enums import UserRole, VerificationStatus

from src.views.auth_views import auth_bp
from src.views.cv_views import cv_bp
from src.views.opportunity_views import opportunity_bp
from src.views.application_views import application_bp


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
        WTF_CSRF_ENABLED=True,
    )

    db.init_app(app)

    csrf = CSRFProtect()
    csrf.init_app(app)

    app.register_blueprint(auth_bp)
    app.register_blueprint(cv_bp)
    app.register_blueprint(opportunity_bp)
    app.register_blueprint(application_bp)

    with app.app_context():
        db.create_all()
        yield app
        db.session.remove()
        db.drop_all()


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
