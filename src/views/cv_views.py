from flask import Blueprint, request, redirect, url_for, flash

from src.controllers.cv_controller import CVController
from src.utils.auth_helpers import get_current_student_id

cv_bp = Blueprint("cv", __name__, url_prefix="/student/cv")


@cv_bp.route("/", methods=["GET"])
def manage_cv():
    student_id = get_current_student_id()

    if student_id is None:
        return "Student login is required.", 401

    return CVController.manage_cv(student_id)


@cv_bp.route("/upload", methods=["POST"])
def upload_cv():
    student_id = get_current_student_id()

    if student_id is None:
        return "Student login is required.", 401

    uploaded_file = request.files.get("cv_file")

    success, message = CVController.upload_cv(
        student_id,
        uploaded_file
    )

    if success:
        flash(message, "success")
    else:
        flash(message, "error")

    return redirect(url_for("cv.manage_cv"))