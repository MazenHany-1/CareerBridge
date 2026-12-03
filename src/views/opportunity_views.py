from flask import Blueprint
from src.controllers.opportunity_controller import OpportunityController

opportunity_bp = Blueprint("opportunity", __name__, url_prefix="/opportunities")

@opportunity_bp.route("/")
def search():
    return OpportunityController.search()

@opportunity_bp.route("/<int:opportunity_id>")
def details(opportunity_id):
    return OpportunityController.details(opportunity_id)
