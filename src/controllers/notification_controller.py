from flask import render_template

class NotificationController:
    @staticmethod
    def notifications():
        return render_template("student/notifications.html")
