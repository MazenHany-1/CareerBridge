
from flask import Blueprint

from src.controllers.message_controller import MessageController
from src.utils.auth_helpers import role_required


message_bp = Blueprint(
    "message",
    __name__,
    url_prefix="/messages"
)


@message_bp.route("/", methods=["GET"])
@role_required("STUDENT", "EMPLOYER")
def messages():
    return MessageController.messages()


@message_bp.route("/<int:application_id>", methods=["GET"])
@role_required("STUDENT", "EMPLOYER")
def conversation(application_id):
    return MessageController.conversation(application_id)


@message_bp.route(
    "/<int:application_id>/send",
    methods=["POST"]
)
@role_required("STUDENT", "EMPLOYER")
def send_message(application_id):
    return MessageController.send_message(application_id)
