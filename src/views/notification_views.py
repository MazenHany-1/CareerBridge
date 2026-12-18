from flask import Blueprint
from src.controllers.notification_controller import NotificationController
from src.utils.auth_helpers import role_required

notification_bp = Blueprint(
    "notification",
    __name__,
    url_prefix="/notifications"
)

@notification_bp.route("/", methods=["GET"])
@role_required("STUDENT", "EMPLOYER")
def notifications():
    return NotificationController.notifications()

@notification_bp.route("/<int:notification_id>/read", methods=["POST"])
@role_required("STUDENT", "EMPLOYER")
def mark_as_read(notification_id):
    return NotificationController.mark_as_read(notification_id)
