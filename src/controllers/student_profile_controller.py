from flask import render_template

class StudentProfileController:
    @staticmethod
    def dashboard():
        return render_template("student/dashboard.html")

    @staticmethod
    def profile():
        return render_template("student/profile.html")
