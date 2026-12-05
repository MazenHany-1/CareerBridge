from flask import Blueprint, abort, flash, redirect, request, url_for

from src.controllers.application_controller import ApplicationController
from src.utils.auth_helpers import get_current_student_id

application_bp = Blueprint("application", __name__)


def _current_student_id():
    student_id = get_current_student_id()
    if student_id is None:
        abort(401)
    return student_id


# Student: Search opportunities
@application_bp.route("/student/opportunities")
def opportunity_search():
    return ApplicationController.opportunity_search(
        keyword=request.args.get("q"),
        opp_type=request.args.get("type"),
        category_id=request.args.get("category", type=int),
        location=request.args.get("location")
    )


# Student: View opportunity details
@application_bp.route("/student/opportunities/<int:opportunity_id>")
def opportunity_details(opportunity_id):
    return ApplicationController.opportunity_details(
        _current_student_id(), opportunity_id
    )


# Student: Apply
@application_bp.route(
    "/student/opportunities/<int:opportunity_id>/apply",
    methods=["POST"]
)
def apply(opportunity_id):
    success, message = ApplicationController.submit_application(
        _current_student_id(),
        opportunity_id,
        request.form.get("cover_letter")
    )

    flash(message, "success" if success else "error")

    if success:
        return redirect(url_for("application.my_applications"))

    return redirect(
        url_for(
            "application.opportunity_details",
            opportunity_id=opportunity_id
        )
    )


# Student: View applications
@application_bp.route("/student/applications")
@application_bp.route("/student/applications/")
def my_applications():
    return ApplicationController.my_applications(
        _current_student_id()
    )


# Student: Withdraw application
@application_bp.route(
    "/student/applications/<int:application_id>/withdraw",
    methods=["POST"]
)
def withdraw(application_id):
    success, message = ApplicationController.withdraw_application(
        _current_student_id(), application_id
    )

    flash(message, "success" if success else "error")
    return redirect(url_for("application.my_applications"))


# Employer: View applicants
@application_bp.route("/student/applications/applicants")
def applicants():
    return ApplicationController.applicants()


# Employer: Accept or reject an application
@application_bp.route(
    "/student/applications/<int:application_id>/<decision>",
    methods=["POST"]
)
def update_application(application_id, decision):
    return ApplicationController.update_application(
        application_id, decision
    )
