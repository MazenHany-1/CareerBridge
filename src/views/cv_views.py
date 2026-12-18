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


ALLOWED_EXTENSIONS = {
    ".pdf": "application/pdf",
    ".docx": (
        "application/vnd.openxmlformats-officedocument."
        "wordprocessingml.document"
    ),
}


def _get_authenticated_student():
    student_id = get_current_student_id()

    if student_id is None:
        abort(401, description="Student login is required.")

    return student_id


def _send_current_cv(as_attachment=False):
    student_id = _get_authenticated_student()

    cv = CVController.get_cv(student_id)

    if cv is None:
        abort(404, description="CV not found.")

    file_path = resolve_cv_path(cv.file_path)

    if not file_path or not os.path.isfile(file_path):
        abort(404, description="CV file does not exist.")

    extension = os.path.splitext(file_path)[1].lower()

    if extension not in ALLOWED_EXTENSIONS:
        abort(404, description="Unsupported CV file type.")

    stored_type = str(cv.file_type).lower().lstrip(".")

    if stored_type != extension.lstrip("."):
        abort(404, description="CV file type mismatch.")

    mimetype = ALLOWED_EXTENSIONS[extension]

    return send_file(
        file_path,
        mimetype=mimetype,
        as_attachment=as_attachment,
        download_name=os.path.basename(cv.file_name),
        conditional=True,
    )


@cv_bp.route("/", methods=["GET"])
def manage_cv():
    student_id = _get_authenticated_student()

    return CVController.manage_cv(student_id)


@cv_bp.route("/upload", methods=["POST"])
def upload_cv():
    student_id = _get_authenticated_student()

    uploaded_file = request.files.get("cv_file")

    if uploaded_file is None or not uploaded_file.filename:
        flash("Please select a CV file.", "error")
        return redirect(url_for("cv.manage_cv"))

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
    student_id = _get_authenticated_student()

    success, message = CVController.delete_cv(student_id)

    flash(message, "success" if success else "error")

    return redirect(url_for("cv.manage_cv"))
