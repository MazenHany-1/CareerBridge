
from flask import Blueprint

from src.controllers.student_profile_controller import StudentProfileController
from src.controllers.notification_controller import NotificationController
from src.utils.auth_helpers import role_required


student_bp = Blueprint(
    "student",
    __name__,
    url_prefix="/student"
)


@student_bp.route("/dashboard", methods=["GET"])
@role_required("STUDENT")
def dashboard():
    return StudentProfileController.dashboard()


@student_bp.route("/profile", methods=["GET", "POST"])
@role_required("STUDENT")
def profile():
    return StudentProfileController.profile()


@student_bp.route("/notifications", methods=["GET"])
@role_required("STUDENT")
def notifications():
    return NotificationController.notifications()
