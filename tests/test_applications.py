
from datetime import date, timedelta

import pytest

from src.extensions import db
from src.models.application import Application
from src.models.cv import CV
from src.models.opportunity import Opportunity
from src.models.enums import ApplicationStatus, OpportunityStatus, OpportunityType
from src.controllers.application_controller import ApplicationController


@pytest.fixture
def opportunity(app, company, category):
    item = Opportunity(
        company_id=company.company_id,
        category_id=category.category_id,
        title="Python Developer Internship",
        description="Python and Flask development",
        requirements="Python basics",
        location="Alexandria",
        type=OpportunityType.INTERNSHIP,
        deadline=date.today() + timedelta(days=10),
        status=OpportunityStatus.OPEN,
    )
    db.session.add(item)
    db.session.commit()
    return item


@pytest.fixture
def student_cv(app, student, tmp_path):
    file_path = tmp_path / "resume.pdf"
    file_path.write_bytes(b"test pdf content")

    item = CV(
        student_id=student.student_id,
        file_name="resume.pdf",
        file_path=str(file_path),
        file_type="pdf",
        file_size=1024,
    )
    db.session.add(item)
    db.session.commit()
    return item


def test_submit_application_success(app, student, student_cv, opportunity):
    success, message = ApplicationController.submit_application(
        student.student_id,
        opportunity.opportunity_id,
        "I am interested in this opportunity."
    )

    assert success is True
    assert message == "Application submitted successfully."

    application = Application.query.filter_by(
        student_id=student.student_id,
        opportunity_id=opportunity.opportunity_id
    ).first()

    assert application is not None
    assert application.cv_id == student_cv.cv_id
    assert application.status == ApplicationStatus.SUBMITTED


def test_student_cannot_apply_twice(app, student, student_cv, opportunity):
    first_result = ApplicationController.submit_application(
        student.student_id, opportunity.opportunity_id
    )
    second_result = ApplicationController.submit_application(
        student.student_id, opportunity.opportunity_id
    )

    assert first_result[0] is True
    assert second_result[0] is False
    assert Application.query.filter_by(
        student_id=student.student_id,
        opportunity_id=opportunity.opportunity_id
    ).count() == 1


def test_student_cannot_apply_without_cv(app, student, opportunity):
    success, message = ApplicationController.submit_application(
        student.student_id,
        opportunity.opportunity_id
    )

    assert success is False
    assert message == "Please upload your CV before applying."


def test_student_cannot_apply_to_closed_opportunity(
    app, student, student_cv, opportunity
):
    opportunity.status = OpportunityStatus.CLOSED
    db.session.commit()

    success, message = ApplicationController.submit_application(
        student.student_id,
        opportunity.opportunity_id
    )

    assert success is False
    assert message == "This opportunity is closed."


def test_student_cannot_apply_after_deadline(
    app, student, student_cv, opportunity
):
    opportunity.deadline = date.today() - timedelta(days=1)
    db.session.commit()

    success, message = ApplicationController.submit_application(
        student.student_id,
        opportunity.opportunity_id
    )

    assert success is False
    assert message == "The application deadline has passed."


def test_student_can_view_own_applications(
    app, student, student_cv, opportunity
):
    ApplicationController.submit_application(
        student.student_id,
        opportunity.opportunity_id
    )

    applications = Application.get_by_student(student.student_id)

    assert len(applications) == 1
    assert applications[0].opportunity_id == opportunity.opportunity_id


def test_student_can_withdraw_application(
    app, student, student_cv, opportunity
):
    success, _ = ApplicationController.submit_application(
        student.student_id,
        opportunity.opportunity_id
    )
    assert success is True

    application = Application.query.filter_by(
        student_id=student.student_id,
        opportunity_id=opportunity.opportunity_id
    ).first()

    withdrawn, message = ApplicationController.withdraw_application(
        student.student_id,
        application.application_id
    )

    assert withdrawn is True
    assert message == "Application withdrawn."
    assert application.status == ApplicationStatus.WITHDRAWN


def test_withdrawn_application_cannot_be_withdrawn_again(
    app, student, student_cv, opportunity
):
    ApplicationController.submit_application(
        student.student_id,
        opportunity.opportunity_id
    )

    application = Application.query.filter_by(
        student_id=student.student_id,
        opportunity_id=opportunity.opportunity_id
    ).first()

    first_result = ApplicationController.withdraw_application(
        student.student_id,
        application.application_id
    )
    second_result = ApplicationController.withdraw_application(
        student.student_id,
        application.application_id
    )

    assert first_result[0] is True
    assert second_result[0] is False
    assert application.status == ApplicationStatus.WITHDRAWN


def test_student_cannot_withdraw_another_students_application(
    app, student, student_cv, opportunity
):
    ApplicationController.submit_application(
        student.student_id,
        opportunity.opportunity_id
    )

    application = Application.query.filter_by(
        student_id=student.student_id,
        opportunity_id=opportunity.opportunity_id
    ).first()

    wrong_student_id = student.student_id + 999

    success, message = ApplicationController.withdraw_application(
        wrong_student_id,
        application.application_id
    )

    assert success is False
    assert message == "Application not found."
    assert application.status == ApplicationStatus.SUBMITTED

def test_opportunity_search_route(app, opportunity):
    client = app.test_client()

    response = client.get("/student/opportunities")

    assert response.status_code == 200
    assert b"Python Developer Internship" in response.data


def test_opportunity_details_route(app, student, opportunity):
    client = app.test_client()

    with client.session_transaction() as session:
        session["student_id"] = student.student_id

    response = client.get(
        f"/student/opportunities/{opportunity.opportunity_id}"
    )

    assert response.status_code == 200


def test_opportunity_details_requires_login(app, opportunity):
    client = app.test_client()

    response = client.get(
        f"/student/opportunities/{opportunity.opportunity_id}"
    )

    assert response.status_code == 401


def test_my_applications_route(app, student):
    client = app.test_client()

    with client.session_transaction() as session:
        session["student_id"] = student.student_id

    response = client.get("/student/applications")

    assert response.status_code == 200


def test_apply_route(app, student, student_cv, opportunity):
    app.config["WTF_CSRF_ENABLED"] = False
    client = app.test_client()

    with client.session_transaction() as session:
        session["student_id"] = student.student_id

    response = client.post(
        f"/student/opportunities/{opportunity.opportunity_id}/apply",
        data={"cover_letter": "I am interested in this opportunity."}
    )

    assert response.status_code == 302
    assert response.headers["Location"].endswith("/student/applications")

    application = Application.query.filter_by(
        student_id=student.student_id,
        opportunity_id=opportunity.opportunity_id
    ).first()

    assert application is not None


def test_withdraw_route(app, student, student_cv, opportunity):
    app.config["WTF_CSRF_ENABLED"] = False
    client = app.test_client()

    with client.session_transaction() as session:
        session["student_id"] = student.student_id

    ApplicationController.submit_application(
        student.student_id,
        opportunity.opportunity_id
    )

    application = Application.query.filter_by(
        student_id=student.student_id,
        opportunity_id=opportunity.opportunity_id
    ).first()

    response = client.post(
        f"/student/applications/{application.application_id}/withdraw"
    )

    assert response.status_code == 302

    db.session.refresh(application)
    assert application.status == ApplicationStatus.WITHDRAWN
