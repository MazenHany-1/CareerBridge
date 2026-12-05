from flask import Blueprint
from src.controllers.application_controller import ApplicationController
from src.utils.auth_helpers import role_required

application_bp = Blueprint("application", __name__, url_prefix="/student/applications")

@application_bp.route("/")
@role_required("STUDENT")
def my_applications():
    return ApplicationController.my_applications()

@application_bp.route("/applicants")
@role_required("EMPLOYER")
def applicants():
    return ApplicationController.applicants()

@application_bp.route("/<int:application_id>/<decision>", methods=["POST"])
@role_required("EMPLOYER")
def update_application(application_id, decision):
    return ApplicationController.update_application(application_id, decision)
