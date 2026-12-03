from flask import Blueprint
from src.controllers.student_profile_controller import StudentProfileController
from src.controllers.notification_controller import NotificationController

student_bp = Blueprint("student", __name__, url_prefix="/student")

@student_bp.route("/dashboard")
def dashboard():
    return StudentProfileController.dashboard()

@student_bp.route("/profile")
def profile():
    return StudentProfileController.profile()

@student_bp.route("/notifications")
def notifications():
    return NotificationController.notifications()
