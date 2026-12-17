from flask import Blueprint
from src.controllers.cv_controller import CVController

cv_bp = Blueprint("cv", __name__, url_prefix="/student/cv")

@cv_bp.route("/", methods=["GET", "POST"])
def manage_cv():
    return CVController.manage_cv()
