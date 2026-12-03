from flask import session

from src.extensions import db
from src.models.user import User
from src.models.enums import UserRole, AccountStatus


def get_current_user():
    """Return the currently logged-in active user."""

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
    """Return the logged-in student's profile ID."""

    user = get_current_user()

    if user is None or user.role != UserRole.STUDENT:
        return None

    if user.student_profile is None:
        return None

    return user.student_profile.student_id


def get_current_company_id():
    """Return the logged-in employer's company ID."""

    user = get_current_user()

    if user is None or user.role != UserRole.EMPLOYER:
        return None

    if user.employer_profile is None:
        return None

    return user.employer_profile.company_id