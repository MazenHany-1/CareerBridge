from flask import render_template

class AuthController:
    @staticmethod
    def login():
        return render_template("auth/login.html")

    @staticmethod
    def register():
        return render_template("auth/register.html")
