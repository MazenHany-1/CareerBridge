from flask import (
    render_template,
    request,
    session,
    flash,
    redirect,
    url_for
)

from sqlalchemy.exc import SQLAlchemyError

from src.repositories.student_profile_repository import StudentProfileRepository
from src.controllers.cv_controller import CVController
from src.repositories.application_repository import ApplicationRepository
from src.repositories.opportunity_repository import OpportunityRepository


class StudentProfileController:

    @staticmethod
    def dashboard():
        if not session.get("user_id"):
            return redirect(url_for("auth.login"))

        student_profile = StudentProfileRepository.get_by_user_id(session["user_id"])
        if student_profile is None:
            flash("Student profile not found.", "error")
            return redirect(url_for("auth.login"))

        applications = ApplicationRepository.get_applications_by_student_user_id(
            session["user_id"]
        )
        opportunities = OpportunityRepository.get_open_opportunities()
        return render_template(
            "student/dashboard.html",
            student_profile=student_profile,
            applications=applications,
            total_applications=len(applications),
            open_opportunities=len(opportunities),
            recent_applications=applications[:5],
            cv=student_profile.cv
        )

    @staticmethod
    def profile():
        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        student_profile = StudentProfileRepository.get_by_user_id(user_id)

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
                StudentProfileRepository.commit()
                flash("Profile updated successfully!", "success")
                return redirect(url_for("student.profile"))

            except SQLAlchemyError:
                StudentProfileRepository.rollback()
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
