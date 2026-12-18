from flask import (
    Blueprint,
    request,
    redirect,
    url_for,
    flash
)

from src.controllers.opportunity_controller import OpportunityController
from src.utils.auth_helpers import (
    get_current_company_id,
    role_required
)


opportunity_bp = Blueprint(
    "opportunity",
    __name__,
    url_prefix="/opportunities"
)


# Student: Search opportunities
@opportunity_bp.route("/", methods=["GET"])
def search():
    return OpportunityController.search()


# Student: View opportunity details
@opportunity_bp.route("/<int:opportunity_id>", methods=["GET"])
def details(opportunity_id):
    return OpportunityController.details(opportunity_id)


# Employer: Manage opportunities
@opportunity_bp.route("/manage", methods=["GET"])
@role_required("EMPLOYER")
def manage():
    company_id = get_current_company_id()

    if company_id is None:
        return "Approved employer login is required.", 403

    return OpportunityController.manage(company_id)


# Employer: Create opportunity
@opportunity_bp.route("/create", methods=["GET", "POST"])
@role_required("EMPLOYER")
def create():
    company_id = get_current_company_id()

    if company_id is None:
        return "Approved employer login is required.", 403

    if request.method == "POST":
        success, message = OpportunityController.save_opportunity(
            company_id,
            request.form
        )

        flash(message, "success" if success else "error")

        if success:
            return redirect(url_for("opportunity.manage"))

    return OpportunityController.opportunity_form(company_id)


# Employer: Edit opportunity
@opportunity_bp.route(
    "/<int:opportunity_id>/edit",
    methods=["GET", "POST"]
)
@role_required("EMPLOYER")
def edit(opportunity_id):
    company_id = get_current_company_id()

    if company_id is None:
        return "Approved employer login is required.", 403

    if request.method == "POST":
        success, message = OpportunityController.save_opportunity(
            company_id,
            request.form,
            opportunity_id
        )

        flash(message, "success" if success else "error")

        if success:
            return redirect(url_for("opportunity.manage"))

    return OpportunityController.opportunity_form(
        company_id,
        opportunity_id
    )


# Employer: Close opportunity
@opportunity_bp.route(
    "/<int:opportunity_id>/close",
    methods=["POST"]
)
@role_required("EMPLOYER")
def close(opportunity_id):
    company_id = get_current_company_id()

    if company_id is None:
        return "Approved employer login is required.", 403

    success, message = OpportunityController.close_opportunity(
        company_id,
        opportunity_id
    )

    flash(message, "success" if success else "error")

    return redirect(url_for("opportunity.manage"))