
import os
import uuid

from flask import current_app, render_template
from src.extensions import db
from src.models.cv import CV
from src.models.student_profile import StudentProfile
from src.utils.file_helpers import validate_file, get_safe_filename


class CVController:

    @staticmethod
    def get_cv(student_id):
        """Retrieve the student's current CV."""
        return CV.query.filter_by(student_id=student_id).first()

    @staticmethod
    def manage_cv(student_id):
        """Display the CV management page."""
        cv = CVController.get_cv(student_id)

        return render_template(
            "student/cv_management.html",
            cv=cv
        )

    @staticmethod
    def upload_cv(student_id, file):
        """Upload a new CV or replace the student's existing CV."""

        # 1. Check that the student exists
        student = db.session.get(StudentProfile, student_id)

        if student is None:
            return False, "Student account was not found."

        # 2. Validate the uploaded file
        is_valid, message = validate_file(file)

        if not is_valid:
            return False, message

        # 3. Get the upload directory
        upload_folder = current_app.config["UPLOAD_FOLDER"]

        if not os.path.isabs(upload_folder):
            project_root = os.path.abspath(
                os.path.join(current_app.root_path, "..")
            )
            upload_folder = os.path.join(project_root, upload_folder)

        upload_folder = os.path.realpath(upload_folder)
        os.makedirs(upload_folder, exist_ok=True)

        # 4. Prepare a unique and safe filename
        original_name = get_safe_filename(file.filename)

        if not original_name or "." not in original_name:
            return False, "Invalid filename."

        extension = original_name.rsplit(".", 1)[1].lower()
        stored_filename = f"{uuid.uuid4().hex}.{extension}"

        file_path = os.path.join(upload_folder, stored_filename)

        # 5. Save the new file
        try:
            file.save(file_path)

            # 6. Find the student's existing CV
            existing_cv = CVController.get_cv(student_id)

            project_root = os.path.abspath(
                os.path.join(current_app.root_path, "..")
            )

            relative_path = os.path.relpath(
                file_path,
                project_root
            )

            file_size = os.path.getsize(file_path)

            if existing_cv:
                old_file_path = existing_cv.file_path

                existing_cv.file_name = original_name
                existing_cv.file_path = relative_path
                existing_cv.file_type = extension
                existing_cv.file_size = file_size

            else:
                old_file_path = None

                new_cv = CV(
                    student_id=student_id,
                    file_name=original_name,
                    file_path=relative_path,
                    file_type=extension,
                    file_size=file_size
                )

                db.session.add(new_cv)

            # 7. Save database changes
            db.session.commit()

        except Exception:
            db.session.rollback()

            # Remove the newly uploaded file if an error occurs
            try:
                if os.path.isfile(file_path):
                    os.remove(file_path)
            except OSError:
                current_app.logger.warning(
                    "Could not remove the new CV file after upload failure.",
                    exc_info=True
                )

            current_app.logger.exception("CV upload failed")

            return False, "An error occurred while uploading the CV."

        # 8. Delete the old file after successful commit
        if old_file_path:
            try:
                old_absolute_path = os.path.realpath(
                    os.path.join(project_root, old_file_path)
                )

                safe_upload_folder = os.path.realpath(upload_folder)

                if (
                    os.path.commonpath(
                        [safe_upload_folder, old_absolute_path]
                    ) == safe_upload_folder
                    and os.path.isfile(old_absolute_path)
                ):
                    os.remove(old_absolute_path)

            except (OSError, ValueError):
                current_app.logger.warning(
                    "Could not delete the old CV file.",
                    exc_info=True
                )

        return True, "CV uploaded successfully."
