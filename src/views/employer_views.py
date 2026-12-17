
import os

from flask import (
    Blueprint,
    current_app,
    send_from_directory,
    abort,
    flash,
    redirect,
    url_for,
)

from src.controllers.employer_profile_controller import EmployerProfileController
from src.controllers.opportunity_controller import OpportunityController
from src.controllers.application_controller import ApplicationController
from src.utils.auth_helpers import role_required


employer_bp = Blueprint("employer", __name__, url_prefix="/employer")

@employer_bp.route("/dashboard")
@role_required("EMPLOYER")
def dashboard():
    return EmployerProfileController.dashboard()


@employer_bp.route("/profile", methods=["GET", "POST"])
@role_required("EMPLOYER")
def profile():
    return EmployerProfileController.profile()


# ==========================================
# COMPANY OPPORTUNITIES
# ==========================================

@employer_bp.route("/opportunities")
@role_required("EMPLOYER")
def opportunities():
    return OpportunityController.manage()


@employer_bp.route("/opportunities/jobs/create", methods=["GET", "POST"])
@role_required("EMPLOYER")
def create_job():
    return OpportunityController.create_job()


@employer_bp.route(
    "/opportunities/jobs/<int:opportunity_id>/edit",
    methods=["GET", "POST"]
)
@role_required("EMPLOYER")
def update_job(opportunity_id):
    return OpportunityController.update_job(opportunity_id)


@employer_bp.route(
    "/opportunities/jobs/<int:opportunity_id>/close",
    methods=["POST"]
)
@role_required("EMPLOYER")
def close_job(opportunity_id):
    return OpportunityController.close_job(opportunity_id)


@employer_bp.route(
    "/opportunities/internships/create",
    methods=["GET", "POST"]
)
@role_required("EMPLOYER")
def create_internship():
    return OpportunityController.create_internship()


@employer_bp.route(
    "/opportunities/internships/<int:opportunity_id>/edit",
    methods=["GET", "POST"]
)
@role_required("EMPLOYER")
def update_internship(opportunity_id):
    return OpportunityController.update_internship(opportunity_id)


@employer_bp.route(
    "/opportunities/internships/<int:opportunity_id>/close",
    methods=["POST"]
)
@role_required("EMPLOYER")
def close_internship(opportunity_id):
    return OpportunityController.close_internship(opportunity_id)


@employer_bp.route("/applicants")
@role_required("EMPLOYER")
def applicants():
    return ApplicationController.applicants()


@employer_bp.route(
    "/opportunities/<int:opportunity_id>/applicants"
)
@role_required("EMPLOYER")
def opportunity_applicants(opportunity_id):
    return ApplicationController.get_opportunity_applications(
        opportunity_id
    )


@employer_bp.route(
    "/applications/<int:application_id>/cv"
)
@role_required("EMPLOYER")
def applicant_cv(application_id):
    return ApplicationController.get_applicant_cv(
        application_id
    )


@employer_bp.route(
    "/applications/<int:application_id>/accept",
    methods=["POST"]
)
@role_required("EMPLOYER")
def accept_application(application_id):
    success, message = ApplicationController.accept_application(
        application_id
    )

    flash(message, "success" if success else "error")

    return redirect(url_for("employer.applicants"))


@employer_bp.route(
    "/applications/<int:application_id>/reject",
    methods=["POST"]
)
@role_required("EMPLOYER")
def reject_application(application_id):
    success, message = ApplicationController.reject_application(
        application_id
    )

    flash(message, "success" if success else "error")

    return redirect(url_for("employer.applicants"))

@employer_bp.route("/logo/<filename>")
@role_required("EMPLOYER")
def company_logo(filename):
    if filename != os.path.basename(filename):
        abort(404)

    return send_from_directory(
        current_app.config["UPLOAD_FOLDER"],
        filename
    )
