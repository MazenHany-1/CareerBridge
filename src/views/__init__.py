from .auth_views import auth_bp
from .student_views import student_bp
from .cv_views import cv_bp
from .opportunity_views import opportunity_bp
from .application_views import application_bp
from .employer_views import employer_bp
from .message_views import message_bp
from .notification_views import notification_bp
from .admin_views import admin_bp

ALL_BLUEPRINTS = [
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
