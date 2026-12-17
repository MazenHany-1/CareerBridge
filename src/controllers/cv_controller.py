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
from src.utils.file_helpers import save_uploaded_cv, UPLOAD_FOLDER


class CVController:

    @staticmethod
    def manage_cv():
        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        user = db.session.get(User, user_id)

        if not user or not user.student_profile:
            flash("Student profile not found.", "error")
            return redirect(url_for("student.dashboard"))

        student = user.student_profile

        if request.method == "POST":
            uploaded_file = request.files.get("cv_file")
            stored_filename = None

            try:
                original_name = uploaded_file.filename if uploaded_file else ""

                stored_filename = save_uploaded_cv(uploaded_file)

                file_path = os.path.join(UPLOAD_FOLDER, stored_filename)
                file_size = os.path.getsize(file_path)
                file_type = stored_filename.rsplit(".", 1)[1].lower()

                old_cv = student.cv
                old_path = (
                    os.path.join(UPLOAD_FOLDER, old_cv.file_path)
                    if old_cv else None
                )

                if old_cv:
                    old_cv.file_name = original_name
                    old_cv.file_path = stored_filename
                    old_cv.file_type = file_type
                    old_cv.file_size = file_size
                else:
                    new_cv = CV(
                        student_id=student.student_id,
                        file_name=original_name,
                        file_path=stored_filename,
                        file_type=file_type,
                        file_size=file_size
                    )
                    db.session.add(new_cv)

                db.session.commit()

                if old_path and os.path.isfile(old_path):
                    try:
                        os.remove(old_path)
                    except OSError:
                        current_app.logger.exception(
                            "Could not delete old CV file."
                        )

                flash("CV uploaded successfully.", "success")

            except ValueError as error:
                db.session.rollback()

                if stored_filename:
                    new_path = os.path.join(UPLOAD_FOLDER, stored_filename)
                    if os.path.isfile(new_path):
                        os.remove(new_path)

                flash(str(error), "error")

            except Exception:
                db.session.rollback()

                if stored_filename:
                    new_path = os.path.join(UPLOAD_FOLDER, stored_filename)
                    if os.path.isfile(new_path):
                        os.remove(new_path)

                current_app.logger.exception("CV upload failed.")
                flash("Could not upload CV. Please try again.", "error")

            return redirect(url_for("cv.manage_cv"))

        return render_template(
            "student/cv_management.html",
            cv=student.cv
        )