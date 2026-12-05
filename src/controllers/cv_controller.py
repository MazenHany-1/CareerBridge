import os
import uuid

from flask import current_app, render_template
from sqlalchemy.exc import SQLAlchemyError

from src.extensions import db
from src.models.cv import CV
from src.models.student_profile import StudentProfile
from src.utils.file_helpers import validate_file, get_safe_filename


class CVController:

    @staticmethod
    def get_cv(student_id):
        return CV.query.filter_by(student_id=student_id).first()

    @staticmethod
    def manage_cv(student_id):
        student = StudentProfile.query.get(student_id)
        if student is None:
            return "Student profile not found.", 404

        cv = CVController.get_cv(student_id)
        return render_template("student/cv_management.html", cv=cv)

    @staticmethod
    def upload_cv(student_id, file):
        student = StudentProfile.query.get(student_id)
        if student is None:
            return False, "Student profile not found."

        valid, message = validate_file(file)
        if not valid:
            return False, message

        original_name = get_safe_filename(file.filename)
        if not original_name:
            return False, "Invalid file name."

        extension = original_name.rsplit(".", 1)[1].lower()
        filename = f"{uuid.uuid4().hex}.{extension}"

        upload_folder = current_app.config["UPLOAD_FOLDER"]
        if not os.path.isabs(upload_folder):
            project_root = os.path.abspath(
                os.path.join(current_app.root_path, "..")
            )
            upload_folder = os.path.join(project_root, upload_folder)

        upload_folder = os.path.realpath(upload_folder)
        os.makedirs(upload_folder, exist_ok=True)

        destination = os.path.join(upload_folder, filename)
        project_root = os.path.abspath(
            os.path.join(current_app.root_path, "..")
        )
        relative_path = os.path.relpath(destination, project_root)

        old_cv = CVController.get_cv(student_id)
        old_path = old_cv.file_path if old_cv else None
        new_cv_file = None

        try:
            file.save(destination)
            new_cv_file = destination

            if old_cv:
                old_cv.file_name = original_name
                old_cv.file_path = relative_path
                old_cv.file_type = extension
                old_cv.file_size = os.path.getsize(destination)
            else:
                new_cv = CV(
                    student_id=student_id,
                    file_name=original_name,
                    file_path=relative_path,
                    file_type=extension,
                    file_size=os.path.getsize(destination)
                )
                db.session.add(new_cv)

            db.session.commit()

            if old_path:
                old_absolute = os.path.realpath(
                    os.path.join(project_root, old_path)
                )
                if (
                    os.path.commonpath([upload_folder, old_absolute])
                    == upload_folder
                    and os.path.isfile(old_absolute)
                    and old_absolute != destination
                ):
                    os.remove(old_absolute)

            return True, "CV uploaded successfully."

        except (OSError, SQLAlchemyError, ValueError) as error:
            db.session.rollback()
            if new_cv_file and os.path.isfile(new_cv_file):
                os.remove(new_cv_file)
            current_app.logger.exception("CV upload failed: %s", error)
            return False, "Could not upload the CV. Please try again."
