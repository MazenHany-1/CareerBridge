
from functools import wraps
from flask import session, redirect, url_for, flash
from src.models.enums import UserRole


def role_required(role):
    def decorator(function):
        @wraps(function)
        def wrapper(*args, **kwargs):
            user_id = session.get("user_id")
            user_role = session.get("role")

            if not user_id:
                return redirect(url_for("auth.login"))

            if isinstance(user_role, str):
                user_role = user_role.upper()

            expected_role = (
                role.value if isinstance(role, UserRole) else str(role).upper()
            )

            actual_role = (
                user_role.value
                if isinstance(user_role, UserRole)
                else user_role
            )

            if actual_role != expected_role:
                flash("You are not authorized to access this page.", "error")
                return redirect(url_for("auth.login"))

            return function(*args, **kwargs)

        return wrapper
    return decorator