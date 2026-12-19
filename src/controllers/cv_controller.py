
from flask import (
    current_app,
    render_template,
    request,
    session,
    flash,
    redirect,
    url_for,
)

from src.models.cv import CV
from src.repositories.cv_repository import CVRepository
from src.adapters.cv_storage_adapter import CVStorageAdapter
from src.strategies.cv_validation_strategy import CVFileValidator
from src.utils.file_helpers import get_safe_filename


def resolve_cv_path(file_path):
    """Keep backward compatibility with other controllers."""
    return CVStorageAdapter.resolve_path(file_path)


class CVController:

    @staticmethod
    def get_student():
        user_id = session.get("user_id")

        if not user_id:
            return None

        return CVRepository.get_student_by_user_id(user_id)

    @staticmethod
    def get_cv(student_id):
        return CVRepository.get_by_student_id(student_id)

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
            student = CVRepository.get_student_by_id(student_id)

            if student is None:
                return False, "Student account was not found."

        def fail(message):
            if session_mode:
                flash(message, "error")
                return redirect(url_for("cv.manage_cv"))

            return False, message

        if file is None or not file.filename:
            return fail("Please select a CV file.")

        validator = CVFileValidator()
        is_valid, message = validator.validate(file)

        if not is_valid:
            return fail(message)

        original_name = get_safe_filename(file.filename)

        if not original_name or "." not in original_name:
            return fail("Invalid filename.")

        extension = original_name.rsplit(".", 1)[1].lower()

        if extension not in {"pdf", "docx"}:
            return fail("Only PDF and DOCX files are allowed.")

        existing_cv = CVController.get_cv(student_id)
        old_file_path = (
            existing_cv.file_path if existing_cv else None
        )

        new_file_path = None

        try:
            new_file_path, file_size = CVStorageAdapter.save(
                file,
                extension
            )

            if existing_cv:
                existing_cv.file_name = original_name
                existing_cv.file_path = new_file_path
                existing_cv.file_type = extension
                existing_cv.file_size = file_size

            else:
                new_cv = CV(
                    student_id=student_id,
                    file_name=original_name,
                    file_path=new_file_path,
                    file_type=extension,
                    file_size=file_size
                )

                CVRepository.add(new_cv)

            CVRepository.commit()

        except Exception:
            CVRepository.rollback()

            if new_file_path:
                try:
                    CVStorageAdapter.delete(new_file_path)
                except OSError:
                    current_app.logger.warning(
                        "Could not remove uploaded CV after failure.",
                        exc_info=True
                    )

            current_app.logger.exception("CV upload failed")

            return fail(
                "An error occurred while uploading the CV."
            )

        # Delete the old file only after the database commit succeeds.
        if old_file_path and old_file_path != new_file_path:
            try:
                CVStorageAdapter.delete(old_file_path)
            except OSError:
                current_app.logger.warning(
                    "Could not delete the previous CV file.",
                    exc_info=True
                )

        if session_mode:
            flash("CV uploaded successfully!", "success")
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
            student = CVRepository.get_student_by_id(student_id)

            if student is None:
                return False, "Student account was not found."

        cv = CVController.get_cv(student_id)

        if cv is None:
            message = "No CV found to delete."

            if session_mode:
                flash(message, "error")
                return redirect(url_for("cv.manage_cv"))

            return False, message

        old_file_path = cv.file_path

        try:
            CVRepository.delete(cv)
            CVRepository.commit()

        except Exception:
            CVRepository.rollback()

            current_app.logger.exception(
                "CV database deletion failed"
            )

            message = "An error occurred while deleting your CV."

            if session_mode:
                flash(message, "error")
                return redirect(url_for("cv.manage_cv"))

            return False, message

        # Delete the physical file only after successful DB deletion.
        try:
            CVStorageAdapter.delete(old_file_path)
        except OSError:
            current_app.logger.warning(
                "CV record deleted, but physical file "
                "could not be removed.",
                exc_info=True
            )

        message = "CV deleted successfully."

        if session_mode:
            flash(message, "success")
            return redirect(url_for("cv.manage_cv"))

        return True, message
