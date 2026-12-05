
from flask import Blueprint

from src.controllers.admin_controller import AdminController
from src.utils.auth_helpers import role_required


admin_bp = Blueprint(
    "admin",
    __name__,
    url_prefix="/admin"
)


@admin_bp.route("/dashboard")
@role_required("ADMIN")
def dashboard():
    return AdminController.dashboard()


@admin_bp.route("/employers")
@role_required("ADMIN")
def employers():
    return AdminController.employers()


@admin_bp.route(
    "/employers/<int:company_id>/approve",
    methods=["POST"]
)
@role_required("ADMIN")
def approve_employer(company_id):
    return AdminController.approve_employer(company_id)


@admin_bp.route(
    "/employers/<int:company_id>/reject",
    methods=["POST"]
)
@role_required("ADMIN")
def reject_employer(company_id):
    
    return AdminController.reject_employer(company_id)


@admin_bp.route("/management")
@role_required("ADMIN")
def management():
    return AdminController.management()


# Suspend / Activate User
@admin_bp.route(
    "/users/<int:user_id>/toggle-status",
    methods=["POST"]
)
@role_required("ADMIN")
def toggle_user_status(user_id):
    return AdminController.toggle_user_status(user_id)

