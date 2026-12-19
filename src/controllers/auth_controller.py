
from flask import render_template, request, redirect, url_for, flash, session
from werkzeug.security import generate_password_hash, check_password_hash
from sqlalchemy.exc import IntegrityError
from sqlalchemy import func

from src.extensions import db
from src.models.user import User
from src.models.student_profile import StudentProfile
from src.models.employer_profile import EmployerProfile
from src.models.enums import UserRole, AccountStatus, VerificationStatus


class AuthController:

    @staticmethod
    def login():
        if request.method == "GET":
            return render_template("auth/login.html")

        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")

        if not email or not password:
            flash("Please enter your email and password.", "error")
            return render_template("auth/login.html")

        user = User.query.filter_by(email=email).first()

        if not user or not check_password_hash(user.password_hash, password):
            flash("Invalid email or password.", "error")
            return render_template("auth/login.html")

        if user.account_status != AccountStatus.ACTIVE:
            flash("Your account is suspended.", "error")
            return render_template("auth/login.html")

        if user.role == UserRole.EMPLOYER:
            employer = EmployerProfile.query.filter_by(
                user_id=user.user_id
            ).first()

            if not employer:
                flash("Company profile not found. Please contact support.", "error")
                return render_template("auth/login.html")

            if employer.verification_status == VerificationStatus.REJECTED:
                flash(
                    "Your company registration was rejected. Please contact the administrator.",
                    "error"
                )
                return render_template("auth/login.html")

            if employer.verification_status == VerificationStatus.PENDING:
                flash(
                    "Your company account is awaiting approval.",
                    "error"
                )
                return render_template("auth/login.html")

            if employer.verification_status != VerificationStatus.APPROVED:
                flash("Unable to verify your company account.", "error")
                return render_template("auth/login.html")

        session.clear()
        session["user_id"] = user.user_id
        session["role"] = user.role.value

        flash("Login successful!", "success")

        if user.role == UserRole.STUDENT:
            return redirect(url_for("student.dashboard"))

        elif user.role == UserRole.EMPLOYER:
            return redirect(url_for("employer.dashboard"))

        elif user.role == UserRole.ADMIN:
            return redirect(url_for("admin.dashboard"))

        session.clear()
        flash("Invalid account role.", "error")
        return render_template("auth/login.html")

    @staticmethod
    def register():
        if request.method == "GET":
            return render_template("auth/register.html")

        name = request.form.get("name", "").strip()
        email = request.form.get("email", "").strip().lower()
        password = request.form.get("password", "")
        confirm_password = request.form.get("confirm_password", "")
        role = request.form.get("role", "")
        company_name = request.form.get("company_name", "").strip()

        if not name or not email or not password or not confirm_password:
            flash("Please fill in all required fields.", "error")
            return render_template("auth/register.html")

        if password != confirm_password:
            flash("Passwords do not match.", "error")
            return render_template("auth/register.html")

        if role not in ["STUDENT", "EMPLOYER"]:
            flash("Please select a valid account type.", "error")
            return render_template("auth/register.html")

        if role == "EMPLOYER" and not company_name:
            flash("Company name is required.", "error")
            return render_template("auth/register.html")

        # Check duplicate email
        existing_user = User.query.filter_by(email=email).first()

        if existing_user:
            flash("This email is already registered.", "error")
            return render_template("auth/register.html")

        # Check duplicate company name (case-insensitive)
        if role == "EMPLOYER":
            existing_company = EmployerProfile.query.filter(
                func.lower(func.trim(EmployerProfile.company_name))
                == company_name.lower()
            ).first()

            if existing_company:
                flash(
                    "A company with this name is already registered. "
                    "Please contact the administrator if the previous registration was rejected.",
                    "error"
                )
                return render_template("auth/register.html")

        new_user = User(
            name=name,
            email=email,
            password_hash=generate_password_hash(password),
            role=UserRole.STUDENT if role == "STUDENT" else UserRole.EMPLOYER,
            account_status=AccountStatus.ACTIVE
        )

        try:
            db.session.add(new_user)
            db.session.flush()

            if role == "STUDENT":
                profile = StudentProfile(
                    user_id=new_user.user_id
                )
            else:
                profile = EmployerProfile(
                    user_id=new_user.user_id,
                    company_name=company_name,
                    verification_status=VerificationStatus.PENDING
                )

            db.session.add(profile)
            db.session.commit()

            flash(
                "Registration successful! You can now log in.",
                "success"
            )
            return redirect(url_for("auth.login"))

        except IntegrityError:
            db.session.rollback()
            flash("This email is already registered.", "error")
            return render_template("auth/register.html")

        except Exception:
            db.session.rollback()
            flash("Registration failed. Please try again.", "error")
            return render_template("auth/register.html")

    @staticmethod
    def logout():
        session.clear()
        flash("You have been logged out.", "success")
        return redirect(url_for("auth.login"))
