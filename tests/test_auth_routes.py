
from src.models.enums import AccountStatus, VerificationStatus
from src.extensions import db


def login_as(client, user_id):
    with client.session_transaction() as session:
        session["user_id"] = user_id


def test_anonymous_cannot_access_cv(app):
    client = app.test_client()

    response = client.get("/student/cv/")

    assert response.status_code == 401


def test_employer_cannot_access_student_cv(app, company):
    client = app.test_client()
    login_as(client, company.user_id)

    response = client.get("/student/cv/")

    assert response.status_code == 401


def test_student_cannot_access_employer_management(app, student):
    client = app.test_client()
    login_as(client, student.user_id)

    response = client.get("/opportunities/manage")

    assert response.status_code == 401


def test_employer_can_access_own_opportunity_management(app, company):
    company.verification_status = VerificationStatus.APPROVED
    db.session.commit()

    client = app.test_client()
    login_as(client, company.user_id)

    response = client.get("/opportunities/manage")

    assert response.status_code == 200


def test_pending_employer_cannot_access_opportunity_management(app, company):
    company.verification_status = VerificationStatus.PENDING
    db.session.commit()

    client = app.test_client()
    login_as(client, company.user_id)

    response = client.get("/opportunities/manage")

    assert response.status_code == 401


def test_rejected_employer_cannot_access_opportunity_management(app, company):
    company.verification_status = VerificationStatus.REJECTED
    db.session.commit()

    client = app.test_client()
    login_as(client, company.user_id)

    response = client.get("/opportunities/manage")

    assert response.status_code == 401


def test_suspended_student_cannot_access_cv(app, student):
    student.user.account_status = AccountStatus.SUSPENDED
    db.session.commit()

    client = app.test_client()
    login_as(client, student.user_id)

    response = client.get("/student/cv/")

    assert response.status_code == 401


def test_student_can_access_own_cv(app, student):
    client = app.test_client()
    login_as(client, student.user_id)

    response = client.get("/student/cv/")

    assert response.status_code == 200


def test_upload_cv_without_csrf_token_is_rejected(app, student):
    app.config["WTF_CSRF_ENABLED"] = True

    client = app.test_client()
    login_as(client, student.user_id)

    response = client.post(
        "/student/cv/upload",
        data={}
    )

    assert response.status_code == 400
