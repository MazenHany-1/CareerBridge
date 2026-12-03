from flask import Blueprint
from src.controllers.notification_controller import NotificationController

notification_bp = Blueprint("notification", __name__, url_prefix="/notifications")

@notification_bp.route("/")
def notifications():
    return NotificationController.notifications()
