
from functools import wraps

from flask import session, redirect, url_for, flash

from src.extensions import db
from src.models.user import User
from src.models.enums import (
    UserRole,
    AccountStatus,
    VerificationStatus
)


def get_current_user():
    user_id = session.get("user_id")

    if user_id is None:
        return None

    user = db.session.get(User, user_id)

    if user is None:
        return None

    if user.account_status != AccountStatus.ACTIVE:
        return None

    return user


def get_current_student_id():
    user = get_current_user()

    if user is None or user.role != UserRole.STUDENT:
        return None

    if user.student_profile is None:
        return None

    return user.student_profile.student_id


def get_current_company_id():
    user = get_current_user()

    if user is None or user.role != UserRole.EMPLOYER:
        return None

    if user.employer_profile is None:
        return None

    if user.employer_profile.verification_status != VerificationStatus.APPROVED:
        return None

    return user.employer_profile.company_id


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):

        if get_current_user() is None:
            flash("Please log in first.", "error")
            return redirect(url_for("auth.login"))

        return view(*args, **kwargs)

    return wrapped_view


def role_required(*allowed_roles):
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):

            user = get_current_user()

            if user is None:
                flash("Please log in first.", "error")
                return redirect(url_for("auth.login"))

            user_role = (
                user.role.name
                if hasattr(user.role, "name")
                else user.role
            )

            normalized_roles = [
                role.name if hasattr(role, "name") else role
                for role in allowed_roles
            ]

            if user_role not in normalized_roles:
                flash(
                    "You are not authorized to access this page.",
                    "error"
                )
                return redirect(url_for("auth.login"))

            return view(*args, **kwargs)

        return wrapped_view
    return decorator
