
import os

from flask import (
    Blueprint,
    request,
    redirect,
    url_for,
    flash,
    send_file,
    abort,
)

from src.controllers.cv_controller import (
    CVController,
    resolve_cv_path,
)
from src.utils.auth_helpers import get_current_student_id


cv_bp = Blueprint("cv", __name__, url_prefix="/student/cv")


def _send_current_cv(as_attachment=False):
    student_id = get_current_student_id()

    if student_id is None:
        abort(401)

    cv = CVController.get_cv(student_id)

    if cv is None:
        abort(404)

    file_path = resolve_cv_path(cv.file_path)

    if file_path is None:
        abort(404)

    extension = os.path.splitext(file_path)[1].lower()

    if extension not in (".pdf", ".docx"):
        abort(404)

    if extension != f".{cv.file_type.lower()}":
        abort(404)

    if not os.path.isfile(file_path):
        abort(404)

    if extension == ".pdf":
        mimetype = "application/pdf"
    else:
        mimetype = (
            "application/vnd.openxmlformats-officedocument."
            "wordprocessingml.document"
        )

    return send_file(
        file_path,
        mimetype=mimetype,
        as_attachment=as_attachment,
        download_name=cv.file_name,
        conditional=True,
    )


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

    flash(message, "success" if success else "error")

    return redirect(url_for("cv.manage_cv"))


@cv_bp.route("/view", methods=["GET"])
def view_cv():
    return _send_current_cv(as_attachment=False)


@cv_bp.route("/download", methods=["GET"])
def download_cv():
    return _send_current_cv(as_attachment=True)


@cv_bp.route("/delete", methods=["POST"])
def delete_cv():
    student_id = get_current_student_id()

    if student_id is None:
        return "Student login is required.", 401

    return CVController.delete_cv()
