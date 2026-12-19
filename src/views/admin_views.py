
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


@admin_bp.route(
    "/students/<int:user_id>/edit",
    methods=["GET", "POST"]
)
@role_required("ADMIN")
def edit_student(user_id):
    return AdminController.edit_student(user_id)


@admin_bp.route(
    "/employers/<int:user_id>/edit",
    methods=["GET", "POST"]
)
@role_required("ADMIN")
def edit_employer(user_id):
    return AdminController.edit_employer(user_id)


@admin_bp.route(
    "/employers/<int:user_id>/delete",
    methods=["POST"]
)
@role_required("ADMIN")
def delete_employer(user_id):
    return AdminController.delete_employer(user_id)


@admin_bp.route(
    "/users/<int:user_id>/toggle-status",
    methods=["POST"]
)
@role_required("ADMIN")
def toggle_user_status(user_id):
    return AdminController.toggle_user_status(user_id)



# ==================================
# CATEGORY ROUTES - FR19
# ==================================

@admin_bp.route("/categories/add", methods=["POST"])
@role_required("ADMIN")
def add_category():
    return AdminController.add_category()


@admin_bp.route(
    "/categories/<int:category_id>/edit",
    methods=["GET", "POST"]
)
@role_required("ADMIN")
def edit_category(category_id):
    return AdminController.edit_category(category_id)


@admin_bp.route(
    "/categories/<int:category_id>/delete",
    methods=["POST"]
)
@role_required("ADMIN")
def delete_category(category_id):
    return AdminController.delete_category(category_id)


# ==================================
# SKILL ROUTES - FR19
# ==================================

@admin_bp.route("/skills/add", methods=["POST"])
@role_required("ADMIN")
def add_skill():
    return AdminController.add_skill()


@admin_bp.route(
    "/skills/<int:skill_id>/edit",
    methods=["GET", "POST"]
)
@role_required("ADMIN")
def edit_skill(skill_id):
    return AdminController.edit_skill(skill_id)


@admin_bp.route(
    "/skills/<int:skill_id>/delete",
    methods=["POST"]
)
@role_required("ADMIN")
def delete_skill(skill_id):
    return AdminController.delete_skill(skill_id)



# ==================================
# SYSTEM NOTIFICATIONS - FR20
# ==================================

@admin_bp.route(
    "/notifications",
    methods=["GET", "POST"]
)
@role_required("ADMIN")
def notifications():
    return AdminController.notifications()

