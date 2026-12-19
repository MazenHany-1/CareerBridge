
import os

from flask import (
    render_template,
    request,
    flash,
    redirect,
    url_for,
    current_app
)

from src.repositories.employer_profile_repository import EmployerProfileRepository
from src.repositories.opportunity_repository import OpportunityRepository
from src.repositories.application_repository import ApplicationRepository
from src.models.enums import UserRole
from src.utils.auth_helpers import get_current_user
from src.utils.file_helpers import save_uploaded_image


class EmployerProfileController:

    @staticmethod
    def dashboard():

        user = get_current_user()

        if user is None or user.role != UserRole.EMPLOYER:
            flash(
                "Please log in with an employer account.",
                "error"
            )
            return redirect(url_for("auth.login"))

        employer_profile = EmployerProfileRepository.get_by_user_id(user.user_id)

        if employer_profile is None:
            flash("Company profile not found.", "error")
            return redirect(url_for("auth.login"))

        opportunities = OpportunityRepository.get_opportunities_by_company(
            employer_profile.company_id
        )
        applications = ApplicationRepository.get_applications_by_company(
            employer_profile.company_id
        )
        return render_template(
            "employer/dashboard.html",
            employer_profile=employer_profile,
            opportunities=opportunities,
            applications=applications,
            total_opportunities=len(opportunities),
            total_applications=len(applications),
            pending_applications=sum(
                1 for item in applications
                if getattr(item.status, "value", str(item.status)) in ("SUBMITTED", "UNDER_REVIEW")
            ),
            recent_applications=applications[:5]
        )

    @staticmethod
    def profile():

        user = get_current_user()

        if user is None or user.role != UserRole.EMPLOYER:
            flash(
                "Please log in with an employer account.",
                "error"
            )
            return redirect(url_for("auth.login"))

        employer_profile = EmployerProfileRepository.get_by_user_id(user.user_id)

        if employer_profile is None:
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

            elif len(company_name) > 150:
                flash(
                    "Company name must not exceed 150 characters.",
                    "error"
                )

            elif len(website) > 255:
                flash(
                    "Website URL must not exceed 255 characters.",
                    "error"
                )

            elif len(description) > 5000:
                flash(
                    "Company description must not exceed 5000 characters.",
                    "error"
                )

            elif len(contact_info) > 255:
                flash(
                    "Contact information must not exceed 255 characters.",
                    "error"
                )

            else:

                old_logo = employer_profile.logo
                new_logo = None

                uploaded_file = request.files.get("logo")

                try:

                    upload_folder = current_app.config.get(
                        "UPLOAD_FOLDER"
                    )

                    if not upload_folder:
                        raise ValueError(
                            "Upload folder is not configured."
                        )

                    os.makedirs(upload_folder, exist_ok=True)

                    if uploaded_file and uploaded_file.filename:

                        new_logo = save_uploaded_image(
                            uploaded_file,
                            upload_folder
                        )

                        if not new_logo:
                            raise ValueError(
                                "Could not save company logo."
                            )

                    employer_profile.company_name = company_name
                    employer_profile.website = website or None
                    employer_profile.description = description or None
                    employer_profile.contact_info = contact_info or None

                    if new_logo:
                        employer_profile.logo = new_logo

                    EmployerProfileRepository.commit()

                    # Delete the old logo only after successful commit.
                    if new_logo and old_logo:

                        old_path = os.path.realpath(
                            os.path.join(upload_folder, old_logo)
                        )

                        safe_upload_folder = os.path.realpath(
                            upload_folder
                        )

                        try:

                            if (
                                os.path.commonpath(
                                    [safe_upload_folder, old_path]
                                ) == safe_upload_folder
                                and os.path.isfile(old_path)
                            ):
                                os.remove(old_path)

                        except (OSError, ValueError):
                            current_app.logger.warning(
                                "Could not remove old company logo.",
                                exc_info=True
                            )

                    flash(
                        "Company profile updated successfully!",
                        "success"
                    )

                    return redirect(
                        url_for("employer.profile")
                    )

                except ValueError as error:

                    EmployerProfileRepository.rollback()

                    if new_logo:
                        new_path = os.path.join(
                            upload_folder,
                            new_logo
                        )

                        try:
                            if os.path.isfile(new_path):
                                os.remove(new_path)
                        except OSError:
                            current_app.logger.warning(
                                "Could not remove uploaded logo.",
                                exc_info=True
                            )

                    flash(str(error), "error")

                except Exception:

                    EmployerProfileRepository.rollback()

                    if new_logo:
                        new_path = os.path.join(
                            upload_folder,
                            new_logo
                        )

                        try:
                            if os.path.isfile(new_path):
                                os.remove(new_path)
                        except OSError:
                            current_app.logger.warning(
                                "Could not remove uploaded logo.",
                                exc_info=True
                            )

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
