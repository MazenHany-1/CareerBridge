import os
from flask import (
    render_template,
    session,
    request,
    redirect,
    url_for,
    flash,
    current_app
)

from src.extensions import db
from src.models.user import User
from src.models.cv import CV
from src.utils.file_helpers import (
    save_uploaded_cv,
    UPLOAD_FOLDER
)


class StudentProfileController:

    @staticmethod
    def dashboard():
        return render_template("student/dashboard.html")

    @staticmethod
    def profile():
        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        user = db.session.get(User, user_id)

        if not user or not user.student_profile:
            flash("Student profile not found.", "error")
            return redirect(url_for("student.dashboard"))

        student = user.student_profile
        cv = student.cv

        return render_template(
            "student/profile.html",
            student=student,
            user=user,
            cv=cv
        )

    @staticmethod
    def upload_cv():
        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        user = db.session.get(User, user_id)

        if not user or not user.student_profile:
            flash("Student profile not found.", "error")
            return redirect(url_for("student.dashboard"))

        student = user.student_profile
        uploaded_file = request.files.get("cv_file")

        try:
            original_name = uploaded_file.filename if uploaded_file else ""

            stored_filename = save_uploaded_cv(uploaded_file)

            file_path = os.path.join(UPLOAD_FOLDER, stored_filename)
            file_size = os.path.getsize(file_path)
            file_type = stored_filename.rsplit(".", 1)[1].lower()

            if student.cv:
                old_path = os.path.join(
                    UPLOAD_FOLDER,
                    student.cv.file_path
                )

                if os.path.isfile(old_path):
                    os.remove(old_path)

                student.cv.file_name = original_name
                student.cv.file_path = stored_filename
                student.cv.file_type = file_type
                student.cv.file_size = file_size

            else:
                cv = CV(
                    student_id=student.student_id,
                    file_name=original_name,
                    file_path=stored_filename,
                    file_type=file_type,
                    file_size=file_size
                )

                db.session.add(cv)

            db.session.commit()
            flash("CV uploaded successfully.", "success")

        except ValueError as error:
            db.session.rollback()
            flash(str(error), "error")

        except Exception:
            db.session.rollback()
            current_app.logger.exception("CV upload failed.")
            flash("Could not upload CV. Please try again.", "error")

        return redirect(url_for("student.profile"))
