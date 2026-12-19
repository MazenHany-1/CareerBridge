from flask import Blueprint

from src.controllers.student_profile_controller import StudentProfileController
from src.controllers.notification_controller import NotificationController
from src.controllers.opportunity_controller import OpportunityController
from src.controllers.application_controller import ApplicationController

from src.utils.auth_helpers import role_required


student_bp = Blueprint(
    "student",
    __name__,
    url_prefix="/student"
)


# =========================
# Student Dashboard
# =========================

@student_bp.route("/dashboard")
@role_required("STUDENT")
def dashboard():
    return StudentProfileController.dashboard()


# =========================
# Student Profile
# =========================

@student_bp.route("/profile", methods=["GET", "POST"])
@role_required("STUDENT")
def profile():
    return StudentProfileController.profile()


# =========================
# Notifications
# =========================

@student_bp.route("/notifications")
@role_required("STUDENT")
def notifications():
    return NotificationController.notifications()


# =========================
# Explore Opportunities
# =========================

@student_bp.route("/opportunities")
@role_required("STUDENT")
def opportunities():
    return OpportunityController.search()


@student_bp.route("/opportunities/<int:opportunity_id>")
@role_required("STUDENT")
def opportunity_details(opportunity_id):
    return OpportunityController.details(opportunity_id)


@student_bp.route(
    "/opportunities/<int:opportunity_id>/apply",
    methods=["POST"]
)
@role_required("STUDENT")
def apply(opportunity_id):
    return ApplicationController.apply(opportunity_id)


# =========================
# My Applications
# =========================

@student_bp.route("/applications")
@role_required("STUDENT")
def my_applications():
    return ApplicationController.my_applications()