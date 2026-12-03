from flask import render_template

class EmployerProfileController:
    @staticmethod
    def dashboard():
        return render_template("employer/dashboard.html")

    @staticmethod
    def profile():
        return render_template("employer/profile.html")
