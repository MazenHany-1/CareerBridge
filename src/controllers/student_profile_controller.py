
from flask import render_template, request, session, flash, redirect, url_for

from src.repositories.student_profile_repository import (
    StudentProfileRepository
)


class StudentProfileController:

    @staticmethod
    def dashboard():
        return render_template("student/dashboard.html")

    @staticmethod
    def profile():
        user_id = session.get("user_id")

        student_profile = StudentProfileRepository.get_by_user_id(
            user_id
        )

        if not student_profile:
            flash("Student profile not found.", "error")
            return redirect(url_for("student.dashboard"))

        if request.method == "POST":
            university = request.form.get("university", "").strip()
            major = request.form.get("major", "").strip()
            graduation_year = request.form.get("graduation_year", "").strip()

            if graduation_year:
                try:
                    graduation_year = int(graduation_year)

                    if graduation_year < 2000 or graduation_year > 2100:
                        raise ValueError

                except ValueError:
                    flash("Please enter a valid graduation year.", "error")
                    return render_template(
                        "student/profile.html",
                        student_profile=student_profile
                    )
            else:
                graduation_year = None

            student_profile.university = university or None
            student_profile.major = major or None
            student_profile.graduation_year = graduation_year

            try:
                StudentProfileRepository.commit()

                flash("Profile updated successfully!", "success")
                return redirect(url_for("student.profile"))

            except Exception:
                StudentProfileRepository.rollback()

                flash(
                    "Something went wrong. Please try again.",
                    "error"
                )

        return render_template(
            "student/profile.html",
            student_profile=student_profile
        )
