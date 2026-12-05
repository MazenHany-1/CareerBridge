import os
import uuid

from flask import (
    render_template, request, session,
    flash, redirect, url_for
)
from werkzeug.utils import secure_filename
from sqlalchemy.exc import SQLAlchemyError

from src.extensions import db
from src.models.cv import CV
from src.models.student_profile import StudentProfile


UPLOAD_FOLDER = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "uploads",
    "cvs"
)

MAX_FILE_SIZE = 5 * 1024 * 1024  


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
    def manage_cv():

        student = CVController.get_student()

        if not student:
            flash("Please log in with a student account.", "error")
            return redirect(url_for("auth.login"))

        cv = CV.query.filter_by(
            student_id=student.student_id
        ).first()

        return render_template(
            "student/cv_management.html",
            cv=cv
        )

    @staticmethod
    def upload_cv():

        student = CVController.get_student()

        if not student:
            flash("Please log in with a student account.", "error")
            return redirect(url_for("auth.login"))

        file = request.files.get("cv_file")

        if not file or not file.filename:
            flash("Please select a CV file.", "error")
            return redirect(url_for("cv.manage_cv"))

        original_name = secure_filename(file.filename)

        if not original_name or "." not in original_name:
            flash("Invalid file name.", "error")
            return redirect(url_for("cv.manage_cv"))

        extension = original_name.rsplit(".", 1)[1].lower()

        if extension != "pdf":
            flash("Only PDF files are allowed.", "error")
            return redirect(url_for("cv.manage_cv"))

        file.stream.seek(0, os.SEEK_END)
        file_size = file.stream.tell()
        file.stream.seek(0)

        if file_size == 0 or file_size > MAX_FILE_SIZE:
            flash("File must be between 1 byte and 5 MB.", "error")
            return redirect(url_for("cv.manage_cv"))

        if file.stream.read(5) != b"%PDF-":
            flash("The uploaded file is not a valid PDF.", "error")
            return redirect(url_for("cv.manage_cv"))

        file.stream.seek(0)

        os.makedirs(UPLOAD_FOLDER, exist_ok=True)

        filename = f"{uuid.uuid4().hex}.pdf"
        file_path = os.path.join(UPLOAD_FOLDER, filename)

        existing_cv = CV.query.filter_by(
            student_id=student.student_id
        ).first()

        old_file_path = existing_cv.file_path if existing_cv else None

        try:
            file.save(file_path)

            if existing_cv:
                existing_cv.file_name = original_name
                existing_cv.file_path = file_path
                existing_cv.file_type = "pdf"
                existing_cv.file_size = file_size

            else:
                new_cv = CV(
                    student_id=student.student_id,
                    file_name=original_name,
                    file_path=file_path,
                    file_type="pdf",
                    file_size=file_size
                )
                db.session.add(new_cv)

            db.session.commit()

            if old_file_path and os.path.isfile(old_file_path):
                os.remove(old_file_path)

            flash("CV uploaded successfully!", "success")

        except (SQLAlchemyError, OSError):
            db.session.rollback()

            if os.path.isfile(file_path):
                os.remove(file_path)

            flash("An error occurred while uploading your CV.", "error")

        return redirect(url_for("cv.manage_cv"))

    @staticmethod
    def delete_cv():

        student = CVController.get_student()

        if not student:
            flash("Please log in with a student account.", "error")
            return redirect(url_for("auth.login"))

        cv = CV.query.filter_by(
            student_id=student.student_id
        ).first()

        if not cv:
            flash("No CV found to delete.", "error")
            return redirect(url_for("cv.manage_cv"))

        file_path = cv.file_path

        try:
            db.session.delete(cv)
            db.session.commit()

            if file_path and os.path.isfile(file_path):
                os.remove(file_path)

            flash("CV deleted successfully!", "success")

        except (SQLAlchemyError, OSError):
            db.session.rollback()
            flash("An error occurred while deleting your CV.", "error")

        return redirect(url_for("cv.manage_cv"))
