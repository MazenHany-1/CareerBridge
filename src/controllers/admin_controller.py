
from flask import render_template, redirect, url_for, flash, abort
from sqlalchemy.exc import SQLAlchemyError
from src.extensions import db

from src.models.student_profile import StudentProfile
from src.models.opportunity import Opportunity
from src.models.application import Application

from src.models.employer_profile import EmployerProfile
from src.models.notification import Notification
from src.models.user import User
from src.models.category import Category
from src.models.skill import Skill

from src.models.enums import (
    VerificationStatus,
    NotificationType,
    UserRole,
    AccountStatus
)


class AdminController:

    @staticmethod
    def dashboard():

        total_students = User.query.filter_by(
            role=UserRole.STUDENT
        ).count()

        total_employers = User.query.filter_by(
            role=UserRole.EMPLOYER
        ).count()

        pending_companies = EmployerProfile.query.filter_by(
            verification_status=VerificationStatus.PENDING
        ).count()

        total_opportunities = Opportunity.query.count()

        total_applications = Application.query.count()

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

        pending_companies = EmployerProfile.query.filter_by(
            verification_status=VerificationStatus.PENDING
        ).order_by(
            EmployerProfile.company_id.desc()
        ).all()

        return render_template(
            "admin/employer_approval.html",
            companies=pending_companies
        )

    @staticmethod
    def approve_employer(company_id):

        company = db.session.get(EmployerProfile, company_id)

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

            db.session.add(notification)
            db.session.commit()

            flash("Company approved successfully!", "success")

        except SQLAlchemyError:
            db.session.rollback()
            flash("An error occurred while approving the company.", "error")

        return redirect(url_for("admin.employers"))

    @staticmethod
    def reject_employer(company_id):

        company = db.session.get(EmployerProfile, company_id)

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

            db.session.add(notification)
            db.session.commit()

            flash("Company rejected successfully!", "success")

        except SQLAlchemyError:
            db.session.rollback()
            flash("An error occurred while rejecting the company.", "error")

        return redirect(url_for("admin.employers"))

    # ADMIN MANAGEMENT

    @staticmethod
    def management():

        students = User.query.filter_by(
            role=UserRole.STUDENT
        ).order_by(
            User.user_id.desc()
        ).all()

        employers = User.query.filter_by(
            role=UserRole.EMPLOYER
        ).order_by(
            User.user_id.desc()
        ).all()

        categories = Category.query.order_by(
            Category.category_id.desc()
        ).all()

        skills = Skill.query.order_by(
            Skill.skill_id.desc()
        ).all()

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

        user = db.session.get(User, user_id)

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

            db.session.commit()
            flash(message, "success")

        except SQLAlchemyError:
            db.session.rollback()
            flash("An error occurred while updating the account.", "error")

        return redirect(url_for("admin.management"))
