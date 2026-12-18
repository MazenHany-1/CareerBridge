import os
import uuid

from flask import (
    current_app,
    render_template,
    request,
    session,
    flash,
    redirect,
    url_for,
)

from src.extensions import db
from src.models.cv import CV
from src.models.student_profile import StudentProfile
from src.utils.file_helpers import validate_file, get_safe_filename


MAX_CV_SIZE = 5 * 1024 * 1024

ALLOWED_EXTENSIONS = {"pdf", "docx"}


def get_upload_folder():
    """Return the absolute path of the CV upload folder."""
    upload_folder = current_app.config["UPLOAD_FOLDER"]

    if not os.path.isabs(upload_folder):
        project_root = os.path.abspath(
            os.path.join(current_app.root_path, "..")
        )
        upload_folder = os.path.join(project_root, upload_folder)

    upload_folder = os.path.realpath(upload_folder)
    os.makedirs(upload_folder, exist_ok=True)

    return upload_folder


def resolve_cv_path(file_path):
    """Resolve a stored CV path and prevent path traversal."""
    if not file_path:
        return None

    upload_folder = get_upload_folder()
    project_root = os.path.abspath(
        os.path.join(current_app.root_path, "..")
    )

    if os.path.isabs(file_path):
        absolute_path = os.path.realpath(file_path)

    elif os.path.basename(file_path) == file_path:
        absolute_path = os.path.realpath(
            os.path.join(upload_folder, file_path)
        )

    else:
        absolute_path = os.path.realpath(
            os.path.join(project_root, file_path)
        )

    try:
        if os.path.commonpath(
            [upload_folder, absolute_path]
        ) != upload_folder:
            return None
    except ValueError:
        return None

    return absolute_path


class CVController:

    @staticmethod
    def get_student():
        user_id = session.get("user_id")

        if not user_id:
            return None

        return StudentProfile.query.filter_by(
            user_id=user_id
        ).first()

    @staticmethod
    def get_cv(student_id):
        return CV.query.filter_by(
            student_id=student_id
        ).first()

    @staticmethod
    def manage_cv(student_id=None):
        if student_id is None:
            student = CVController.get_student()

            if not student:
                flash(
                    "Please log in with a student account.",
                    "error"
                )
                return redirect(url_for("auth.login"))

            student_id = student.student_id

        cv = CVController.get_cv(student_id)

        return render_template(
            "student/cv_management.html",
            cv=cv
        )

    @staticmethod
    def upload_cv(student_id=None, file=None):
        session_mode = student_id is None

        if session_mode:
            student = CVController.get_student()

            if not student:
                flash(
                    "Please log in with a student account.",
                    "error"
                )
                return redirect(url_for("auth.login"))

            student_id = student.student_id
            file = request.files.get("cv_file")

        else:
            student = db.session.get(
                StudentProfile,
                student_id
            )

            if student is None:
                return False, "Student account was not found."

        def fail(message):
            if session_mode:
                flash(message, "error")
                return redirect(url_for("cv.manage_cv"))

            return False, message

        if file is None or not file.filename:
            return fail("Please select a CV file.")

        is_valid, message = validate_file(file)

        if not is_valid:
            if file.filename.lower().endswith(".docx"):
                message = "The uploaded DOCX file is corrupted or invalid."

            return fail(message)

        original_name = get_safe_filename(file.filename)

        if not original_name or "." not in original_name:
            return fail("Invalid filename.")

        extension = original_name.rsplit(".", 1)[1].lower()

        if extension not in ALLOWED_EXTENSIONS:
            return fail("Only PDF and DOCX files are allowed.")

        file_path = None
        old_file_path = None

        try:
            upload_folder = get_upload_folder()

            stored_filename = (
                f"{uuid.uuid4().hex}.{extension}"
            )

            file_path = os.path.join(
                upload_folder,
                stored_filename
            )

            existing_cv = CVController.get_cv(student_id)

            if existing_cv:
                old_file_path = resolve_cv_path(
                    existing_cv.file_path
                )

            file.save(file_path)

            file_size = os.path.getsize(file_path)

            if file_size == 0:
                raise ValueError("Uploaded file is empty.")

            if file_size > MAX_CV_SIZE:
                raise ValueError("CV file exceeds the 5 MB limit.")

            if existing_cv:
                existing_cv.file_name = original_name
                existing_cv.file_path = file_path
                existing_cv.file_type = extension
                existing_cv.file_size = file_size

            else:
                new_cv = CV(
                    student_id=student_id,
                    file_name=original_name,
                    file_path=file_path,
                    file_type=extension,
                    file_size=file_size
                )

                db.session.add(new_cv)

            db.session.commit()

        except Exception:
            db.session.rollback()

            try:
                if file_path and os.path.isfile(file_path):
                    os.remove(file_path)
            except OSError:
                current_app.logger.warning(
                    "Could not remove uploaded file after failure.",
                    exc_info=True
                )

            current_app.logger.exception("CV upload failed")

            return fail(
                "An error occurred while uploading the CV."
            )

        if old_file_path and old_file_path != file_path:
            try:
                if os.path.isfile(old_file_path):
                    os.remove(old_file_path)
            except OSError:
                current_app.logger.warning(
                    "Could not delete the previous CV file.",
                    exc_info=True
                )

        if session_mode:
            flash(
                "CV uploaded successfully!",
                "success"
            )
            return redirect(url_for("cv.manage_cv"))

        return True, "CV uploaded successfully."

    @staticmethod
    def delete_cv(student_id=None):
        session_mode = student_id is None

        if session_mode:
            student = CVController.get_student()

            if not student:
                flash(
                    "Please log in with a student account.",
                    "error"
                )
                return redirect(url_for("auth.login"))

            student_id = student.student_id

        else:
            student = db.session.get(
                StudentProfile,
                student_id
            )

            if student is None:
                return False, "Student account was not found."

        cv = CVController.get_cv(student_id)

        if cv is None:
            message = "No CV found to delete."

            if session_mode:
                flash(message, "error")
                return redirect(url_for("cv.manage_cv"))

            return False, message

        file_path = resolve_cv_path(cv.file_path)

        try:
            db.session.delete(cv)
            db.session.commit()

        except Exception:
            db.session.rollback()

            current_app.logger.exception(
                "CV database deletion failed"
            )

            message = "An error occurred while deleting your CV."

            if session_mode:
                flash(message, "error")
                return redirect(url_for("cv.manage_cv"))

            return False, message

        if file_path and os.path.isfile(file_path):
            try:
                os.remove(file_path)
            except OSError:
                current_app.logger.warning(
                    "CV record deleted, but physical file could not be removed.",
                    exc_info=True
                )

        message = "CV deleted successfully."

        if session_mode:
            flash(message, "success")
            return redirect(url_for("cv.manage_cv"))

        return True, message