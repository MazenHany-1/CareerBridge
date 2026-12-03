from flask import render_template

class CVController:
    @staticmethod
    def manage_cv():
        return render_template("student/cv_management.html")
