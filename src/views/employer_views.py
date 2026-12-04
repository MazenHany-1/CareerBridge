
from flask import Blueprint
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

@employer_bp.route("/opportunities")
def opportunities():
    return OpportunityController.manage()

@employer_bp.route("/applicants")
def applicants():
    return ApplicationController.applicants()
