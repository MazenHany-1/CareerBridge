from flask import render_template

class ApplicationController:
    @staticmethod
    def my_applications():
        return render_template("student/my_applications.html")

    @staticmethod
    def applicants():
        return render_template("employer/applicants.html")
