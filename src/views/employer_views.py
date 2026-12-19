
from flask import Blueprint
from src.controllers.employer_profile_controller import EmployerProfileController
from src.controllers.opportunity_controller import OpportunityController
from src.controllers.application_controller import ApplicationController
from src.utils.auth_helpers import role_required
from src.controllers.notification_controller import NotificationController
employer_bp = Blueprint("employer", __name__, url_prefix="/employer")


@employer_bp.route("/dashboard")
@role_required("EMPLOYER")
def dashboard():
    return EmployerProfileController.dashboard()

@employer_bp.route("/notifications")
@role_required("EMPLOYER")
def notifications():
    return NotificationController.employer_notifications()


@employer_bp.route("/profile", methods=["GET", "POST"])
@role_required("EMPLOYER")
def profile():
    return EmployerProfileController.profile()


@employer_bp.route("/opportunities", methods=["GET", "POST"])
@role_required("EMPLOYER")
def opportunities():
    return OpportunityController.manage()

@employer_bp.route("/applicants")
@role_required("EMPLOYER")
def applicants():
    return ApplicationController.applicants()


@employer_bp.route(
    "/applications/<int:application_id>/accept",
    methods=["POST"]
)
@role_required("EMPLOYER")
def accept_application(application_id):
    return ApplicationController.update_application(
        application_id, "accept"
    )


@employer_bp.route(
    "/applications/<int:application_id>/reject",
    methods=["POST"]
)
@role_required("EMPLOYER")
def reject_application(application_id):
    return ApplicationController.update_application(
        application_id, "reject"
    )
