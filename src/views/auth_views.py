from flask import Blueprint
from src.controllers.auth_controller import AuthController

auth_bp = Blueprint("auth", __name__, url_prefix="/auth")

@auth_bp.route("/login")
def login():
    return AuthController.login()

@auth_bp.route("/register")
def register():
    return AuthController.register()
