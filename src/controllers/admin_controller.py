from flask import render_template

class AdminController:
    @staticmethod
    def dashboard():
        return render_template("admin/dashboard.html")

    @staticmethod
    def employers():
        return render_template("admin/employer_approval.html")

    @staticmethod
    def management():
        return render_template("admin/management.html")
