
from flask import render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash

from src.extensions import db
from src.models.user import User
from src.models.student_profile import StudentProfile
from src.models.employer_profile import EmployerProfile
from src.models.enums import UserRole, AccountStatus


class AuthController:

    @staticmethod
    def login():
        if request.method == "GET":
            return render_template("auth/login.html")

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        user = User.query.filter_by(email=email).first()

        if not user or not check_password_hash(user.password_hash, password):
            flash("Invalid email or password.", "error")
            return redirect(url_for("auth.login"))

        if user.account_status != AccountStatus.ACTIVE:
            flash("Your account is suspended.", "error")
            return redirect(url_for("auth.login"))

        session.clear()
        session["user_id"] = user.user_id
        session["role"] = user.role.value

        if user.role == UserRole.EMPLOYER:
            return redirect(url_for("employer.dashboard"))

        if user.role == UserRole.STUDENT:
            return redirect(url_for("student.dashboard"))

        return redirect(url_for("admin.dashboard"))

    @staticmethod
    def register():
        if request.method == "GET":
            return render_template("auth/register.html")

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        role_value = request.form.get("role", "").strip().upper()
        company_name = request.form.get("company_name", "").strip()

        if not name or not email or not password:
            flash("Please fill in all required fields.", "error")
            return redirect(url_for("auth.register"))

        if len(password) < 8:
            flash("Password must be at least 8 characters.", "error")
            return redirect(url_for("auth.register"))

        try:
            role = UserRole(role_value)
        except ValueError:
            flash("Please select a valid account type.", "error")
            return redirect(url_for("auth.register"))

        if role == UserRole.ADMIN:
            flash("Admin registration is not allowed.", "error")
            return redirect(url_for("auth.register"))

        if role == UserRole.EMPLOYER and not company_name:
            flash("Company name is required.", "error")
            return redirect(url_for("auth.register"))

        if User.query.filter_by(email=email).first():
            flash("This email is already registered.", "error")
            return redirect(url_for("auth.register"))

        try:
            user = User(
                name=name,
                email=email,
                password_hash=generate_password_hash(password),
                role=role,
                account_status=AccountStatus.ACTIVE
            )

            db.session.add(user)
            db.session.flush()

            if role == UserRole.STUDENT:
                db.session.add(StudentProfile(user_id=user.user_id))

            elif role == UserRole.EMPLOYER:
                db.session.add(
                    EmployerProfile(
                        user_id=user.user_id,
                        company_name=company_name
                    )
                )

            db.session.commit()
            flash("Registration successful. Please log in.", "success")
            return redirect(url_for("auth.login"))

        except Exception:
            db.session.rollback()
            flash("Registration failed. Please try again.", "error")
            return redirect(url_for("auth.register"))

    @staticmethod
    def logout():
        session.clear()
        flash("You have been logged out.", "success")
        return redirect(url_for("auth.login"))
