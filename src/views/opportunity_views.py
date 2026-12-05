
from flask import (
    Blueprint,
    request,
    redirect,
    url_for,
    flash
)

from src.controllers.opportunity_controller import OpportunityController
from src.utils.auth_helpers import get_current_company_id


opportunity_bp = Blueprint(
    "opportunity",
    __name__,
    url_prefix="/opportunities"
)


# Member 3: Search opportunities
@opportunity_bp.route("/")
def search():
    return OpportunityController.search()


# Member 3: View opportunity details
@opportunity_bp.route("/<int:opportunity_id>")
def details(opportunity_id):
    return OpportunityController.details(opportunity_id)


# Member 2: Manage opportunities
@opportunity_bp.route("/manage", methods=["GET", "POST"])
def manage():
    company_id = get_current_company_id()

    if company_id is None:
        return "Approved employer login is required.", 401

    return OpportunityController.manage(company_id)


# Member 2: Create opportunity
@opportunity_bp.route("/create", methods=["GET", "POST"])
def create():
    company_id = get_current_company_id()

    if company_id is None:
        return "Approved employer login is required.", 401

    if request.method == "POST":
        success, message = OpportunityController.save_opportunity(
            company_id,
            request.form
        )

        flash(message, "success" if success else "error")

        if success:
            return redirect(url_for("opportunity.manage"))

    return OpportunityController.opportunity_form(company_id)


# Member 2: Edit opportunity
@opportunity_bp.route(
    "/<int:opportunity_id>/edit",
    methods=["GET", "POST"]
)
def edit(opportunity_id):
    company_id = get_current_company_id()

    if company_id is None:
        return "Approved employer login is required.", 401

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


# Member 2: Close opportunity
@opportunity_bp.route(
    "/<int:opportunity_id>/close",
    methods=["POST"]
)
def close(opportunity_id):
    company_id = get_current_company_id()

    if company_id is None:
        return "Approved employer login is required.", 401

    success, message = OpportunityController.close_opportunity(
        company_id,
        opportunity_id
    )

    flash(message, "success" if success else "error")

    return redirect(url_for("opportunity.manage"))
