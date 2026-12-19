
from functools import wraps

from flask import session, abort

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

    student_profile = user.student_profile

    if student_profile is None:
        return None

    return student_profile.student_id


def get_current_employer_profile():
    user = get_current_user()

    if user is None or user.role != UserRole.EMPLOYER:
        return None

    return user.employer_profile


def get_current_company_id():
    employer_profile = get_current_employer_profile()

    if employer_profile is None:
        return None

    if employer_profile.verification_status != VerificationStatus.APPROVED:
        return None

    return employer_profile.company_id


def login_required(view):
    @wraps(view)
    def wrapped_view(*args, **kwargs):
        if get_current_user() is None:
            abort(401)

        return view(*args, **kwargs)

    return wrapped_view


def role_required(*allowed_roles):
    def decorator(view):
        @wraps(view)
        def wrapped_view(*args, **kwargs):
            user = get_current_user()

            if user is None:
                abort(401)

            actual_role = (
                user.role.value
                if hasattr(user.role, "value")
                else str(user.role).upper()
            )

            normalized_roles = [
                role.value if isinstance(role, UserRole)
                else str(role).upper()
                for role in allowed_roles
            ]

            if actual_role not in normalized_roles:
                abort(401)

            if actual_role == UserRole.EMPLOYER.value:
                if user.employer_profile is None:
                    abort(401)

                if (
                    user.employer_profile.verification_status
                    != VerificationStatus.APPROVED
                ):
                    abort(401)

            return view(*args, **kwargs)

        return wrapped_view

    return decorator
