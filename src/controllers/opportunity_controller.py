from flask import render_template

class OpportunityController:
    @staticmethod
    def search():
        return render_template("student/opportunity_search.html")

    @staticmethod
    def details(opportunity_id):
        return render_template(
            "student/opportunity_details.html",
            opportunity_id=opportunity_id
        )

    @staticmethod
    def manage():
        return render_template("employer/opportunity_management.html")
