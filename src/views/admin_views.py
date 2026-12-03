from flask import Blueprint
from src.controllers.admin_controller import AdminController

admin_bp = Blueprint("admin", __name__, url_prefix="/admin")

@admin_bp.route("/dashboard")
def dashboard():
    return AdminController.dashboard()

@admin_bp.route("/employers")
def employers():
    return AdminController.employers()

@admin_bp.route("/management")
def management():
    return AdminController.management()
