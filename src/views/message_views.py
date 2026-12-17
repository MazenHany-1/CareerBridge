from flask import Blueprint
from src.controllers.message_controller import MessageController
from src.utils.auth_helpers import role_required

message_bp = Blueprint("message", __name__, url_prefix="/messages")

@message_bp.route("/")
@role_required("EMPLOYER")
def messages():
    return MessageController.messages()

@message_bp.route("/<int:application_id>/conversation")
@role_required("EMPLOYER")
def conversation(application_id):
    return MessageController.get_conversation(application_id)

@message_bp.route("/<int:application_id>/send", methods=["POST"])
@role_required("EMPLOYER")
def send_message(application_id):
    return MessageController.send_message(application_id)
