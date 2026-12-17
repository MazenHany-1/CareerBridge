import os
from flask import (
    render_template,
    request,
    session,
    flash,
    redirect,
    url_for,
    current_app,
)

from src.extensions import db
from src.models.employer_profile import EmployerProfile
from src.utils.file_helpers import save_uploaded_image


class EmployerProfileController:

    @staticmethod
    def dashboard():
        return render_template("employer/dashboard.html")

    @staticmethod
    def profile():

        user_id = session.get("user_id")

        if not user_id:
            return redirect(url_for("auth.login"))

        employer_profile = EmployerProfile.query.filter_by(
            user_id=user_id
        ).first()

        if not employer_profile:
            flash("Company profile not found.", "error")
            return redirect(url_for("employer.dashboard"))

        if request.method == "POST":

            company_name = request.form.get(
                "company_name", ""
            ).strip()

            website = request.form.get(
                "website", ""
            ).strip()

            description = request.form.get(
                "description", ""
            ).strip()

            contact_info = request.form.get(
                "contact_info", ""
            ).strip()

            if not company_name:
                flash("Company name is required.", "error")
                return render_template(
                    "employer/profile.html",
                    employer_profile=employer_profile
                )

            if len(company_name) > 150:
                flash("Company name is too long.", "error")
                return render_template(
                    "employer/profile.html",
                    employer_profile=employer_profile
                )

            if website and len(website) > 255:
                flash("Website URL is too long.", "error")
                return render_template(
                    "employer/profile.html",
                    employer_profile=employer_profile
                )

            if contact_info and len(contact_info) > 255:
                flash("Contact information is too long.", "error")
                return render_template(
                    "employer/profile.html",
                    employer_profile=employer_profile
                )

            old_logo = employer_profile.logo
            new_logo = None

            uploaded_file = request.files.get("logo")

            try:
                if uploaded_file and uploaded_file.filename:
                    new_logo = save_uploaded_image(
                        uploaded_file,
                        current_app.config["UPLOAD_FOLDER"]
                    )

                employer_profile.company_name = company_name
                employer_profile.website = website or None
                employer_profile.description = description or None
                employer_profile.contact_info = contact_info or None

                if new_logo:
                    employer_profile.logo = new_logo

                db.session.commit()

                if new_logo and old_logo:
                    old_path = os.path.join(
                        current_app.config["UPLOAD_FOLDER"],
                        old_logo
                    )

                    if os.path.isfile(old_path):
                        os.remove(old_path)

                flash(
                    "Company profile updated successfully!",
                    "success"
                )

                return redirect(url_for("employer.profile"))

            except ValueError as error:
                db.session.rollback()

                if new_logo:
                    new_path = os.path.join(
                        current_app.config["UPLOAD_FOLDER"],
                        new_logo
                    )

                    if os.path.isfile(new_path):
                        os.remove(new_path)

                flash(str(error), "error")

            except Exception:
                db.session.rollback()

                if new_logo:
                    new_path = os.path.join(
                        current_app.config["UPLOAD_FOLDER"],
                        new_logo
                    )

                    if os.path.isfile(new_path):
                        os.remove(new_path)

                current_app.logger.exception(
                    "Company profile update failed."
                )

                flash(
                    "Something went wrong. Please try again.",
                    "error"
                )

        return render_template(
            "employer/profile.html",
            employer_profile=employer_profile
        )
