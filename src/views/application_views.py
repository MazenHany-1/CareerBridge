from flask import Blueprint
from src.controllers.application_controller import ApplicationController

application_bp = Blueprint("application", __name__, url_prefix="/student/applications")

@application_bp.route("/")
def my_applications():
    return ApplicationController.my_applications()
