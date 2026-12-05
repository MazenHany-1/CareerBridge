from flask import Blueprint
from src.controllers.cv_controller import CVController
from src.utils.auth_helpers import role_required


cv_bp = Blueprint("cv", __name__, url_prefix="/student/cv")

@cv_bp.route("/", methods=["GET"])
def manage_cv():
    return CVController.manage_cv()

@cv_bp.route("/upload", methods=["POST"])
def upload_cv():
    return CVController.upload_cv()

@cv_bp.route("/delete", methods=["POST"])
def delete_cv():
    return CVController.delete_cv()
