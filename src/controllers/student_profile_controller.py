
from flask import (
    render_template,
    request,
    session,
    flash,
    redirect,
    url_for
)

from sqlalchemy.exc import SQLAlchemyError

from src.extensions import db
from src.models.student_profile import StudentProfile
from src.controllers.cv_controller import CVController


class StudentProfileController:

    @staticmethod
    def dashboard():
        if not session.get("user_id"):
            return redirect(url_for("auth.login"))

        return render_template("student/dashboard.html")

    @staticmethod
    def profile():
        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        student_profile = StudentProfile.query.filter_by(
            user_id=user_id
        ).first()

        if not student_profile:
            flash("Student profile not found.", "error")
            return redirect(url_for("student.dashboard"))

        if request.method == "POST":
            university = request.form.get("university", "").strip()
            major = request.form.get("major", "").strip()
            graduation_year_input = request.form.get(
                "graduation_year", ""
            ).strip()

            graduation_year = None

            if graduation_year_input:
                try:
                    graduation_year = int(graduation_year_input)

                    if not 2000 <= graduation_year <= 2100:
                        raise ValueError

                except ValueError:
                    flash(
                        "Please enter a valid graduation year.",
                        "error"
                    )
                    return StudentProfileController.render_profile(
                        student_profile
                    )

            student_profile.university = university or None
            student_profile.major = major or None
            student_profile.graduation_year = graduation_year

            try:
                db.session.commit()
                flash("Profile updated successfully!", "success")
                return redirect(url_for("student.profile"))

            except SQLAlchemyError:
                db.session.rollback()
                flash(
                    "Something went wrong. Please try again.",
                    "error"
                )

        return StudentProfileController.render_profile(student_profile)

    @staticmethod
    def render_profile(student_profile):
        return render_template(
            "student/profile.html",
            student_profile=student_profile,
            student=student_profile,
            user=student_profile.user,
            cv=student_profile.cv
        )

    @staticmethod
    def upload_cv():
        return CVController.upload_cv()
