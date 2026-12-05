
import os

from flask import (
    Blueprint,
    request,
    redirect,
    url_for,
    flash,
    current_app,
    send_file,
    abort,
)

from src.controllers.cv_controller import CVController
from src.utils.auth_helpers import get_current_student_id


cv_bp = Blueprint("cv", __name__, url_prefix="/student/cv")


def _send_current_cv(as_attachment=False):
    student_id = get_current_student_id()

    if student_id is None:
        abort(401)

    # Retrieve only the logged-in student's CV.
    cv = CVController.get_cv(student_id)

    if cv is None:
        abort(404)

    # Resolve the project root.
    project_root = os.path.abspath(
        os.path.join(current_app.root_path, "..")
    )

    # Resolve the configured upload directory.
    upload_folder = current_app.config["UPLOAD_FOLDER"]

    if not os.path.isabs(upload_folder):
        upload_folder = os.path.join(project_root, upload_folder)

    upload_folder = os.path.realpath(upload_folder)

    # Resolve the stored CV path.
    file_path = os.path.realpath(
        os.path.join(project_root, cv.file_path)
    )

    # Make sure the file is inside the CV upload directory.
    try:
        if os.path.commonpath(
            [upload_folder, file_path]
        ) != upload_folder:
            abort(404)
    except ValueError:
        abort(404)

    # Allow only PDF and DOCX files.
    extension = os.path.splitext(file_path)[1].lower()

    if extension not in (".pdf", ".docx"):
        abort(404)

    if extension != f".{cv.file_type.lower()}":
        abort(404)

    if not os.path.isfile(file_path):
        abort(404)

    # Set the correct MIME type.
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

    if success:
        flash(message, "success")
    else:
        flash(message, "error")

    return redirect(url_for("cv.manage_cv"))


@cv_bp.route("/view", methods=["GET"])
def view_cv():
    return _send_current_cv(as_attachment=False)


@cv_bp.route("/download", methods=["GET"])
def download_cv():
    return _send_current_cv(as_attachment=True)
