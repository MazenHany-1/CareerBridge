
from flask import (
    Blueprint,
    request,
    redirect,
    url_for,
    flash,
    abort,
)

from src.controllers.cv_controller import CVController
from src.adapters.cv_storage_adapter import CVStorageAdapter
from src.utils.auth_helpers import get_current_student_id


cv_bp = Blueprint(
    "cv",
    __name__,
    url_prefix="/student/cv"
)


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

    response = CVStorageAdapter.download(
        cv.file_path,
        cv.file_name,
        cv.file_type,
        as_attachment=as_attachment
    )

    if response is None:
        abort(404, description="CV file is missing or invalid.")

    return response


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
