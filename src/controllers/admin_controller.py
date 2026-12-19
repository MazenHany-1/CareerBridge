
from flask import render_template, redirect, url_for, flash, abort
from sqlalchemy.exc import SQLAlchemyError

from src.repositories.admin_repository import AdminRepository
from src.models.notification import Notification

from src.models.enums import (
    VerificationStatus,
    NotificationType,
    UserRole,
    AccountStatus
)


class AdminController:

    @staticmethod
    def dashboard():

        total_students = AdminRepository.count_users_by_role(
            UserRole.STUDENT
        )

        total_employers = AdminRepository.count_users_by_role(
            UserRole.EMPLOYER
        )

        pending_companies = AdminRepository.count_pending_companies()

        total_opportunities = AdminRepository.count_opportunities()

        total_applications = AdminRepository.count_applications()

        return render_template(
            "admin/dashboard.html",
            total_students=total_students,
            total_employers=total_employers,
            pending_companies=pending_companies,
            total_opportunities=total_opportunities,
            total_applications=total_applications
        )

    # EMPLOYER APPROVAL

    @staticmethod
    def employers():

        pending_companies = AdminRepository.get_pending_companies()

        return render_template(
            "admin/employer_approval.html",
            companies=pending_companies
        )

    @staticmethod
    def approve_employer(company_id):

        company = AdminRepository.get_company_by_id(company_id)

        if not company:
            abort(404)

        if company.verification_status != VerificationStatus.PENDING:
            flash("This company has already been reviewed.", "error")
            return redirect(url_for("admin.employers"))

        try:
            company.verification_status = VerificationStatus.APPROVED

            notification = Notification(
                user_id=company.user_id,
                message="Your company has been approved!",
                notification_type=NotificationType.ANNOUNCEMENT
            )

            AdminRepository.add_notification(notification)
            AdminRepository.commit()

            flash("Company approved successfully!", "success")

        except SQLAlchemyError:
            AdminRepository.rollback()
            flash("An error occurred while approving the company.", "error")

        return redirect(url_for("admin.employers"))

    @staticmethod
    def reject_employer(company_id):

        company = AdminRepository.get_company_by_id(company_id)

        if not company:
            abort(404)

        if company.verification_status != VerificationStatus.PENDING:
            flash("This company has already been reviewed.", "error")
            return redirect(url_for("admin.employers"))

        try:
            company.verification_status = VerificationStatus.REJECTED

            notification = Notification(
                user_id=company.user_id,
                message="Your company registration has been rejected.",
                notification_type=NotificationType.ANNOUNCEMENT
            )

            AdminRepository.add_notification(notification)
            AdminRepository.commit()

            flash("Company rejected successfully!", "success")

        except SQLAlchemyError:
            AdminRepository.rollback()
            flash("An error occurred while rejecting the company.", "error")

        return redirect(url_for("admin.employers"))

    # ADMIN MANAGEMENT

    @staticmethod
    def management():

        students = AdminRepository.get_users_by_role(UserRole.STUDENT)

        employers = AdminRepository.get_users_by_role(UserRole.EMPLOYER)

        categories = AdminRepository.get_all_categories()

        skills = AdminRepository.get_all_skills()

        return render_template(
            "admin/management.html",
            students=students,
            employers=employers,
            categories=categories,
            skills=skills
        )

    # SUSPEND / ACTIVATE USER ACCOUNTS

    @staticmethod
    def toggle_user_status(user_id):

        user = AdminRepository.get_user_by_id(user_id)

        if not user:
            abort(404)

        if user.role not in [
            UserRole.STUDENT,
            UserRole.EMPLOYER
        ]:
            flash("This account cannot be managed here.", "error")
            return redirect(url_for("admin.management"))

        if user.account_status not in [
            AccountStatus.ACTIVE,
            AccountStatus.SUSPENDED
        ]:
            flash("Invalid account status.", "error")
            return redirect(url_for("admin.management"))

        try:
            if user.account_status == AccountStatus.ACTIVE:
                user.account_status = AccountStatus.SUSPENDED
                message = "Account suspended successfully!"
            else:
                user.account_status = AccountStatus.ACTIVE
                message = "Account activated successfully!"

            AdminRepository.commit()
            flash(message, "success")

        except SQLAlchemyError:
            AdminRepository.rollback()
            flash("An error occurred while updating the account.", "error")

        return redirect(url_for("admin.management"))
