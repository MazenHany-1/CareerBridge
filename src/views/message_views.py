from flask import Blueprint
from src.controllers.message_controller import MessageController

message_bp = Blueprint("message", __name__, url_prefix="/messages")

@message_bp.route("/")
def messages():
    return MessageController.messages()
