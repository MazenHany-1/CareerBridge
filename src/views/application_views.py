
from flask import Blueprint

from src.controllers.application_controller import ApplicationController
from src.utils.auth_helpers import role_required

application_bp = Blueprint(
    "application",
    __name__,
    url_prefix="/student/applications"
)


# Student: View all applications
@application_bp.route("/", methods=["GET"])
@role_required("STUDENT")
def my_applications():
    return ApplicationController.my_applications()


# Student: Apply for an opportunity
@application_bp.route(
    "/opportunity/<int:opportunity_id>/apply",
    methods=["POST"]
)
@role_required("STUDENT")
def apply_to_opportunity(opportunity_id):
    return ApplicationController.apply_to_opportunity(opportunity_id)


# Student: Withdraw an application
@application_bp.route(
    "/<int:application_id>/withdraw",
    methods=["POST"]
)
@role_required("STUDENT")
def withdraw_application(application_id):
    return ApplicationController.withdraw_application(application_id)


# Employer: View received applications
@application_bp.route("/applicants", methods=["GET"])
@role_required("EMPLOYER")
def applicants():
    return ApplicationController.applicants()


# Employer: Accept or reject an application
@application_bp.route(
    "/<int:application_id>/<decision>",
    methods=["POST"]
)
@role_required("EMPLOYER")
def update_application(application_id, decision):
    return ApplicationController.update_application(
        application_id,
        decision
    )
