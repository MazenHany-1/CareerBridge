from flask import render_template

class MessageController:
    @staticmethod
    def messages():
        return render_template("employer/message.html")
