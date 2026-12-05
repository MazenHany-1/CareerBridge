from flask import Blueprint
from src.controllers.opportunity_controller import OpportunityController
from src.utils.auth_helpers import role_required

opportunity_bp = Blueprint("opportunity", __name__, url_prefix="/opportunities")


@opportunity_bp.route("/")
def search():
    return OpportunityController.search()


@opportunity_bp.route("/<int:opportunity_id>")
def details(opportunity_id):
    return OpportunityController.details(opportunity_id)


@opportunity_bp.route("/manage", methods=["GET", "POST"])
@role_required("EMPLOYER")
def manage():
    return OpportunityController.manage()
