
from flask import render_template, request, session, flash, redirect, url_for

from src.repositories.employer_profile_repository import (
    EmployerProfileRepository
)


class EmployerProfileController:

    @staticmethod
    def dashboard():
        return render_template("employer/dashboard.html")

    @staticmethod
    def profile():
        user_id = session.get("user_id")

        employer_profile = EmployerProfileRepository.get_by_user_id(
            user_id
        )

        if not employer_profile:
            flash("Company profile not found.", "error")
            return redirect(url_for("employer.dashboard"))

        if request.method == "POST":
            company_name = request.form.get("company_name", "").strip()
            website = request.form.get("website", "").strip()
            description = request.form.get("description", "").strip()
            contact_info = request.form.get("contact_info", "").strip()

            if not company_name:
                flash("Company name is required.", "error")
                return render_template(
                    "employer/profile.html",
                    employer_profile=employer_profile
                )

            employer_profile.company_name = company_name
            employer_profile.website = website or None
            employer_profile.description = description or None
            employer_profile.contact_info = contact_info or None

            try:
                EmployerProfileRepository.commit()

                flash(
                    "Company profile updated successfully!",
                    "success"
                )

                return redirect(url_for("employer.profile"))

            except Exception:
                EmployerProfileRepository.rollback()

                flash(
                    "Something went wrong. Please try again.",
                    "error"
                )

        return render_template(
            "employer/profile.html",
            employer_profile=employer_profile
        )
