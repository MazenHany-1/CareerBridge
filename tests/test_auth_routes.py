
from src.models.enums import AccountStatus, VerificationStatus
from src.extensions import db
from datetime import date

from src.models.opportunity import Opportunity
from src.models.enums import OpportunityType, OpportunityStatus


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
    client = app.test_client()
    login_as(client, student.user_id)

    response = client.post(
        "/student/cv/upload",
        data={}
    )

    assert response.status_code == 400

def create_test_opportunity(company, category):
    opportunity = Opportunity(
        company_id=company.company_id,
        category_id=category.category_id,
        title="Python Developer",
        description="Python development opportunity",
        requirements="Python knowledge",
        location="Cairo",
        type=OpportunityType.INTERNSHIP,
        duration="3 months",
        deadline=date(2027, 1, 30),
        status=OpportunityStatus.OPEN,
    )
    db.session.add(opportunity)
    db.session.commit()
    return opportunity


def test_anonymous_cannot_access_create_opportunity(app):
    client = app.test_client()

    response = client.get("/opportunities/create")

    assert response.status_code == 401


def test_student_cannot_access_create_opportunity(app, student):
    client = app.test_client()

    login_as(client, student.user_id)

    response = client.get("/opportunities/create")

    assert response.status_code == 401


def test_pending_employer_cannot_create_opportunity(app, company):
    company.verification_status = VerificationStatus.PENDING
    db.session.commit()

    client = app.test_client()
    login_as(client, company.user_id)

    response = client.get("/opportunities/create")

    assert response.status_code == 401


def test_approved_employer_can_access_create_opportunity(
    app, company, category
):
    company.verification_status = VerificationStatus.APPROVED
    db.session.commit()

    client = app.test_client()
    login_as(client, company.user_id)

    response = client.get("/opportunities/create")

    assert response.status_code == 200


def test_employer_can_access_own_edit_page(
    app, company, category
):
    company.verification_status = VerificationStatus.APPROVED
    db.session.commit()

    opportunity = create_test_opportunity(company, category)

    client = app.test_client()
    login_as(client, company.user_id)

    response = client.get(
        f"/opportunities/{opportunity.opportunity_id}/edit"
    )

    assert response.status_code == 200


def test_employer_cannot_edit_another_company_opportunity(
    app, company, other_company, category
):
    company.verification_status = VerificationStatus.APPROVED
    other_company.verification_status = VerificationStatus.APPROVED
    db.session.commit()

    opportunity = create_test_opportunity(company, category)

    client = app.test_client()
    login_as(client, other_company.user_id)

    response = client.get(
        f"/opportunities/{opportunity.opportunity_id}/edit"
    )

    assert response.status_code == 404


def test_employer_cannot_close_another_company_opportunity(
    app, company, other_company, category
):
    company.verification_status = VerificationStatus.APPROVED
    other_company.verification_status = VerificationStatus.APPROVED
    db.session.commit()

    opportunity = create_test_opportunity(company, category)

    app.config["WTF_CSRF_ENABLED"] = False

    client = app.test_client()
    login_as(client, other_company.user_id)

    response = client.post(
        f"/opportunities/{opportunity.opportunity_id}/close"
    )

    db.session.refresh(opportunity)

    assert response.status_code == 302
    assert opportunity.status == OpportunityStatus.OPEN


def test_owner_can_close_own_opportunity(
    app, company, category
):
    company.verification_status = VerificationStatus.APPROVED
    db.session.commit()

    opportunity = create_test_opportunity(company, category)

    app.config["WTF_CSRF_ENABLED"] = False

    client = app.test_client()
    login_as(client, company.user_id)

    response = client.post(
        f"/opportunities/{opportunity.opportunity_id}/close"
    )

    db.session.refresh(opportunity)

    assert response.status_code == 302
    assert opportunity.status == OpportunityStatus.CLOSED
