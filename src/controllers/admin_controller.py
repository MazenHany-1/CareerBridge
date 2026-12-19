
from flask import render_template, redirect, url_for, flash, request, abort
from sqlalchemy.exc import SQLAlchemyError
from src.repositories.admin_repository import AdminRepository

from src.models.notification import Notification
from src.models.category import Category
from src.models.skill import Skill
from src.models.student_profile import StudentProfile

from src.models.enums import (
    VerificationStatus,
    NotificationType,
    UserRole,
    AccountStatus,
    OpportunityType
)


class AdminController:


    # ==================================
    # ADMIN DASHBOARD - FR21
    # ==================================

    @staticmethod
    def dashboard():

        # Total Students
        total_students = AdminRepository.count_users_by_role(UserRole.STUDENT)

        # Total Employers
        total_employers = AdminRepository.count_users_by_role(UserRole.EMPLOYER)

        # Total Users (Students + Employers)
        total_users = AdminRepository.count_all_managed_users()

        # Pending Companies
        pending_companies = AdminRepository.count_pending_companies()

        # Total Opportunities
        total_opportunities = AdminRepository.count_opportunities()

        # Total Job Vacancies
        total_jobs = AdminRepository.count_opportunities_by_type(OpportunityType.JOB)

        # Total Internships
        total_internships = AdminRepository.count_opportunities_by_type(OpportunityType.INTERNSHIP)

        # Total Applications
        total_applications = AdminRepository.count_applications()

        return render_template(
            "admin/dashboard.html",
            total_students=total_students,
            total_employers=total_employers,
            total_users=total_users,
            pending_companies=pending_companies,
            total_opportunities=total_opportunities,
            total_jobs=total_jobs,
            total_internships=total_internships,
            total_applications=total_applications
        )


    # ==================================
    # EMPLOYER APPROVAL - FR18
    # ==================================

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
        if company is None:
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

            AdminRepository.add(notification)
            AdminRepository.commit()

            flash("Company approved successfully!", "success")

        except SQLAlchemyError:
            AdminRepository.rollback()
            flash(
                "An error occurred while approving the company.",
                "error"
            )

        return redirect(url_for("admin.employers"))

    @staticmethod
    def reject_employer(company_id):

        company = AdminRepository.get_company_by_id(company_id)
        if company is None:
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

            AdminRepository.add(notification)
            AdminRepository.commit()

            flash("Company rejected successfully!", "success")

        except SQLAlchemyError:
            AdminRepository.rollback()
            flash(
                "An error occurred while rejecting the company.",
                "error"
            )

        return redirect(url_for("admin.employers"))

    # ==================================
    # ADMIN MANAGEMENT
    # ==================================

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

    # ==================================
    # SUSPEND / ACTIVATE USER ACCOUNTS
    # ==================================
    @staticmethod
    def toggle_user_status(user_id):

        user = AdminRepository.get_user_by_id(user_id)

        if user is None:
            abort(404)

        if user.role not in [
        UserRole.STUDENT,
        UserRole.EMPLOYER
    ]:
            flash("Invalid user type.", "danger")
            return redirect(url_for("admin.management"))

        if user.account_status == AccountStatus.ACTIVE:
            new_status = AccountStatus.SUSPENDED
            message = "Account suspended successfully!"

        elif user.account_status == AccountStatus.SUSPENDED:
            new_status = AccountStatus.ACTIVE
            message = "Account activated successfully!"

        else:
            flash("Invalid account status.", "danger")
            return redirect(url_for("admin.management"))

        try:
            user.account_status = new_status
            AdminRepository.commit()
            flash(message, "success")

        except Exception:
            AdminRepository.rollback()
            flash("Failed to update account status.", "danger")

        return redirect(url_for("admin.management"))

    # ==================================
    # EDIT STUDENT
    # ==================================

    @staticmethod
    def edit_student(user_id):

        student = AdminRepository.get_user_by_id_and_role(user_id, UserRole.STUDENT)
        if student is None:
            abort(404)

        if request.method == "POST":

            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip()
            university = request.form.get("university", "").strip()
            major = request.form.get("major", "").strip()
            graduation_year = request.form.get(
                "graduation_year", ""
            ).strip()

            if not name or not email:
                flash("Name and email are required.", "error")
                return redirect(
                    url_for("admin.edit_student", user_id=user_id)
                )

            existing_email = AdminRepository.get_user_by_email_excluding_id(email, user_id)

            if existing_email:
                flash("This email is already used.", "error")
                return redirect(
                    url_for("admin.edit_student", user_id=user_id)
                )

            try:
                if graduation_year:
                    graduation_year = int(graduation_year)

                    if graduation_year < 1900 or graduation_year > 2100:
                        raise ValueError
                else:
                    graduation_year = None

            except ValueError:
                flash("Please enter a valid graduation year.", "error")
                return redirect(
                    url_for("admin.edit_student", user_id=user_id)
                )

            try:
                student.name = name
                student.email = email

                if not student.student_profile:
                    student.student_profile = StudentProfile()

                student.student_profile.university = university or None
                student.student_profile.major = major or None
                student.student_profile.graduation_year = graduation_year

                AdminRepository.commit()

                flash("Student updated successfully!", "success")
                return redirect(url_for("admin.management"))

            except SQLAlchemyError:
                AdminRepository.rollback()
                flash(
                    "An error occurred while updating the student.",
                    "error"
                )

        return render_template(
            "admin/edit_student.html",
            student=student
        )

    # ==================================
    # EDIT EMPLOYER - FR17
    # ==================================

    @staticmethod
    def edit_employer(user_id):

        employer = AdminRepository.get_user_by_id_and_role(user_id, UserRole.EMPLOYER)
        if employer is None:
            abort(404)

        company = employer.employer_profile

        if not company:
            flash("Company profile not found.", "error")
            return redirect(url_for("admin.management"))

        if request.method == "POST":

            name = request.form.get("name", "").strip()
            email = request.form.get("email", "").strip()
            company_name = request.form.get(
                "company_name", ""
            ).strip()
            website = request.form.get("website", "").strip()
            description = request.form.get(
                "description", ""
            ).strip()
            contact_info = request.form.get(
                "contact_info", ""
            ).strip()

            if not name or not email or not company_name:
                flash(
                    "Name, email and company name are required.",
                    "error"
                )
                return redirect(
                    url_for("admin.edit_employer", user_id=user_id)
                )

            existing_email = AdminRepository.get_user_by_email_excluding_id(email, user_id)

            if existing_email:
                flash("This email is already used.", "error")
                return redirect(
                    url_for("admin.edit_employer", user_id=user_id)
                )

            try:
                employer.name = name
                employer.email = email

                company.company_name = company_name
                company.website = website or None
                company.description = description or None
                company.contact_info = contact_info or None

                AdminRepository.commit()

                flash("Employer updated successfully!", "success")
                return redirect(url_for("admin.management"))

            except SQLAlchemyError:
                AdminRepository.rollback()
                flash(
                    "An error occurred while updating the employer.",
                    "error"
                )

        return render_template(
            "admin/edit_employer.html",
            employer=employer,
            company=company
        )
    # ==================================
    # DELETE EMPLOYER - FR17
    # ==================================

    @staticmethod
    def delete_employer(user_id):

        employer = AdminRepository.get_user_by_id_and_role(user_id, UserRole.EMPLOYER)
        if employer is None:
            abort(404)

        company = employer.employer_profile

        if not company:
            flash("Company profile not found.", "error")
            return redirect(url_for("admin.management"))

        # Check if the company has opportunities
        existing_opportunity = AdminRepository.get_opportunity_by_company_id(company.company_id)

        if existing_opportunity:
            flash(
                "Cannot delete this employer because the company "
                "has opportunities linked to it. Suspend the account instead.",
                "error"
            )
            return redirect(url_for("admin.management"))

        # Check if the employer has messages
        existing_message = AdminRepository.get_message_for_user(user_id)

        if existing_message:
            flash(
                "Cannot delete this employer because related messages exist.",
                "error"
            )
            return redirect(url_for("admin.management"))

        try:

            # Delete employer notifications first
            AdminRepository.delete_user_notifications(user_id)

            # Delete company profile
            AdminRepository.delete(company)

            # Delete employer account
            AdminRepository.delete(employer)

            AdminRepository.commit()

            flash(
                "Employer deleted successfully!",
                "success"
            )

        except SQLAlchemyError as e:

            AdminRepository.rollback()

            print("DELETE EMPLOYER ERROR:", str(e))

            flash(
                "Could not delete this employer because related records exist.",
                "error"
            )

        return redirect(url_for("admin.management"))




    # ==================================
    # CATEGORY MANAGEMENT - FR19
    # ==================================

    @staticmethod
    def add_category():

        category_name = request.form.get(
            "category_name", ""
        ).strip()

        description = request.form.get(
            "description", ""
        ).strip()

        if not category_name:
            flash("Category name is required.", "error")
            return redirect(url_for("admin.management"))

        existing = AdminRepository.get_category_by_name(category_name)

        if existing:
            flash("This category already exists.", "error")
            return redirect(url_for("admin.management"))

        try:
            category = Category(
                category_name=category_name,
                description=description or None
            )

            AdminRepository.add(category)
            AdminRepository.commit()

            flash("Category added successfully!", "success")

        except SQLAlchemyError:
            AdminRepository.rollback()
            flash("Could not add category.", "error")

        return redirect(url_for("admin.management"))

    @staticmethod
    def edit_category(category_id):

        category = AdminRepository.get_category_by_id(category_id)
        if category is None:
            abort(404)

        if request.method == "POST":

            category_name = request.form.get(
                "category_name", ""
            ).strip()

            description = request.form.get(
                "description", ""
            ).strip()

            if not category_name:
                flash("Category name is required.", "error")
                return redirect(
                    url_for("admin.edit_category", category_id=category_id)
                )

            existing = AdminRepository.get_category_by_name_excluding_id(category_name, category_id)

            if existing:
                flash("This category name is already used.", "error")
                return redirect(
                    url_for("admin.edit_category", category_id=category_id)
                )

            try:
                category.category_name = category_name
                category.description = description or None

                AdminRepository.commit()

                flash("Category updated successfully!", "success")
                return redirect(url_for("admin.management"))

            except SQLAlchemyError:
                AdminRepository.rollback()
                flash("Could not update category.", "error")

        return render_template(
            "admin/edit_taxonomy.html",
            item=category,
            item_type="category"
        )

    @staticmethod
    def delete_category(category_id):

        category = AdminRepository.get_category_by_id(category_id)
        if category is None:
            abort(404)

        if category.opportunities:
            flash(
                "Cannot delete this category because opportunities use it.",
                "error"
            )
            return redirect(url_for("admin.management"))

        try:
            AdminRepository.delete(category)
            AdminRepository.commit()

            flash("Category deleted successfully!", "success")

        except SQLAlchemyError:
            AdminRepository.rollback()
            flash("Could not delete category.", "error")

        return redirect(url_for("admin.management"))

    # ==================================
    # SKILL MANAGEMENT - FR19
    # ==================================

    @staticmethod
    def add_skill():

        skill_name = request.form.get(
            "skill_name", ""
        ).strip()

        if not skill_name:
            flash("Skill name is required.", "error")
            return redirect(url_for("admin.management"))

        existing = AdminRepository.get_skill_by_name(skill_name)

        if existing:
            flash("This skill already exists.", "error")
            return redirect(url_for("admin.management"))

        try:
            skill = Skill(skill_name=skill_name)

            AdminRepository.add(skill)
            AdminRepository.commit()

            flash("Skill added successfully!", "success")

        except SQLAlchemyError:
            AdminRepository.rollback()
            flash("Could not add skill.", "error")

        return redirect(url_for("admin.management"))

    @staticmethod
    def edit_skill(skill_id):

        skill = AdminRepository.get_skill_by_id(skill_id)
        if skill is None:
            abort(404)

        if request.method == "POST":

            skill_name = request.form.get(
                "skill_name", ""
            ).strip()

            if not skill_name:
                flash("Skill name is required.", "error")
                return redirect(
                    url_for("admin.edit_skill", skill_id=skill_id)
                )

            existing = AdminRepository.get_skill_by_name_excluding_id(skill_name, skill_id)

            if existing:
                flash("This skill name is already used.", "error")
                return redirect(
                    url_for("admin.edit_skill", skill_id=skill_id)
                )

            try:
                skill.skill_name = skill_name

                AdminRepository.commit()

                flash("Skill updated successfully!", "success")
                return redirect(url_for("admin.management"))

            except SQLAlchemyError:
                AdminRepository.rollback()
                flash("Could not update skill.", "error")

        return render_template(
            "admin/edit_taxonomy.html",
            item=skill,
            item_type="skill"
        )

    @staticmethod
    def delete_skill(skill_id):

        skill = AdminRepository.get_skill_by_id(skill_id)
        if skill is None:
            abort(404)

        if skill.student_skills or skill.opportunity_skills:
            flash(
                "Cannot delete this skill because students or opportunities use it.",
                "error"
            )
            return redirect(url_for("admin.management"))

        try:
            AdminRepository.delete(skill)
            AdminRepository.commit()

            flash("Skill deleted successfully!", "success")

        except SQLAlchemyError:
            AdminRepository.rollback()
            flash("Could not delete skill.", "error")

        return redirect(url_for("admin.management"))



    # ==================================
    # BROADCAST NOTIFICATIONS - FR20
    # ==================================

    @staticmethod
    def notifications():

        if request.method == "POST":

            message = request.form.get(
                "message", ""
            ).strip()

            audience = request.form.get(
                "audience", ""
            ).strip()

            if not message:
                flash("Notification message is required.", "error")
                return redirect(url_for("admin.notifications"))

            # Select recipients
            recipients = AdminRepository.get_users_for_audience(audience)

            if recipients is None:
                flash("Please select a valid audience.", "error")
                return redirect(url_for("admin.notifications"))

            if not recipients:
                flash("No users found for this audience.", "error")
                return redirect(url_for("admin.notifications"))

            try:
                notifications = []

                for user in recipients:
                    notification = Notification(
                        user_id=user.user_id,
                        message=message,
                        notification_type=NotificationType.ANNOUNCEMENT
                    )

                    notifications.append(notification)

                AdminRepository.add_all(notifications)
                AdminRepository.commit()

                flash(
                    f"Notification sent successfully to {len(recipients)} users!",
                    "success"
                )

            except SQLAlchemyError as e:
                AdminRepository.rollback()
                print("BROADCAST NOTIFICATION ERROR:", str(e))

                flash(
                    "An error occurred while sending notifications.",
                    "error"
                )

            return redirect(url_for("admin.notifications"))

        # Get all announcement notifications
        sent_notifications = AdminRepository.get_announcement_notifications(
            NotificationType.ANNOUNCEMENT
        )

        # Group notifications sent at the same minute
        grouped_notifications = {}

        for notification in sent_notifications:

            sent_time = notification.created_at.strftime(
                "%Y-%m-%d %H:%M"
            )

            key = (notification.message, sent_time)

            if key not in grouped_notifications:
                grouped_notifications[key] = {
                    "message": notification.message,
                    "sent_time": sent_time,
                    "total_recipients": 0,
                    "read_count": 0,
                    "unread_count": 0
                }

            grouped_notifications[key]["total_recipients"] += 1

            if notification.read_at:
                grouped_notifications[key]["read_count"] += 1
            else:
                grouped_notifications[key]["unread_count"] += 1

        sent_notifications = list(
            grouped_notifications.values()
        )

        return render_template(
            "admin/notifications.html",
            sent_notifications=sent_notifications
        )
