
import os

from flask import (
    Blueprint,
    current_app,
    send_from_directory,
    abort,
)

from src.controllers.employer_profile_controller import EmployerProfileController
from src.controllers.opportunity_controller import OpportunityController
from src.controllers.application_controller import ApplicationController

from src.utils.auth_helpers import (
    role_required,
    get_current_employer_profile,
)


employer_bp = Blueprint(
    "employer",
    __name__,
    url_prefix="/employer"
)


@employer_bp.route("/dashboard", methods=["GET"])
@role_required("EMPLOYER")
def dashboard():
    return EmployerProfileController.dashboard()


@employer_bp.route("/profile", methods=["GET", "POST"])
@role_required("EMPLOYER")
def profile():
    return EmployerProfileController.profile()


@employer_bp.route("/opportunities", methods=["GET"])
@role_required("EMPLOYER")
def opportunities():
    return OpportunityController.manage()


@employer_bp.route("/applicants", methods=["GET"])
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
        application_id,
        "accept"
    )


@employer_bp.route(
    "/applications/<int:application_id>/reject",
    methods=["POST"]
)
@role_required("EMPLOYER")
def reject_application(application_id):
    return ApplicationController.update_application(
        application_id,
        "reject"
    )


@employer_bp.route(
    "/applications/<int:application_id>/cv",
    methods=["GET"]
)
@role_required("EMPLOYER")
def view_applicant_cv(application_id):
    return ApplicationController.application_cv(
        application_id,
        as_attachment=False
    )


@employer_bp.route(
    "/applications/<int:application_id>/cv/download",
    methods=["GET"]
)
@role_required("EMPLOYER")
def download_applicant_cv(application_id):
    return ApplicationController.application_cv(
        application_id,
        as_attachment=True
    )


@employer_bp.route("/logo/<filename>", methods=["GET"])
@role_required("EMPLOYER")
def company_logo(filename):

    company = get_current_employer_profile()

    if company is None:
        abort(403)

    # Prevent directory traversal
    if filename != os.path.basename(filename):
        abort(404)

    # Ensure the logo belongs to the logged-in company
    if company.logo != filename:
        abort(404)

    upload_folder = current_app.config["UPLOAD_FOLDER"]

    return send_from_directory(
        upload_folder,
        filename
    )
