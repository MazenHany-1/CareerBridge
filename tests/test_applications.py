
from src.extensions import db
from src.models.application import Application
from src.models.notification import Notification
from src.models.enums import (
    UserRole,
    ApplicationStatus,
    OpportunityStatus,
    NotificationType,
)


def login_student(client, student):
    with client.session_transaction() as session:
        session["user_id"] = student.user_id
        session["role"] = UserRole.STUDENT.value


def login_employer(client, company):
    with client.session_transaction() as session:
        session["user_id"] = company.user_id
        session["role"] = UserRole.EMPLOYER.value


def test_student_can_apply(client, student, cv, opportunity):
    login_student(client, student)

    response = client.post(
        f"/student/applications/opportunity/{opportunity.opportunity_id}/apply"
    )

    assert response.status_code == 302

    application = Application.query.filter_by(
        student_id=student.student_id,
        opportunity_id=opportunity.opportunity_id
    ).first()

    assert application is not None
    assert application.cv_id == cv.cv_id
    assert application.status == ApplicationStatus.SUBMITTED


def test_student_cannot_apply_without_cv(client, student, opportunity):
    login_student(client, student)

    response = client.post(
        f"/student/applications/opportunity/{opportunity.opportunity_id}/apply"
    )

    assert response.status_code == 302

    application = Application.query.filter_by(
        student_id=student.student_id,
        opportunity_id=opportunity.opportunity_id
    ).first()

    assert application is None


def test_student_cannot_apply_twice(
    client, student, cv, opportunity
):
    login_student(client, student)

    first_response = client.post(
        f"/student/applications/opportunity/{opportunity.opportunity_id}/apply"
    )
    second_response = client.post(
        f"/student/applications/opportunity/{opportunity.opportunity_id}/apply"
    )

    assert first_response.status_code == 302
    assert second_response.status_code == 302

    applications = Application.query.filter_by(
        student_id=student.student_id,
        opportunity_id=opportunity.opportunity_id
    ).all()

    assert len(applications) == 1


def test_student_cannot_apply_to_closed_opportunity(
    client, student, cv, opportunity
):
    login_student(client, student)

    opportunity.status = OpportunityStatus.CLOSED
    db.session.commit()

    response = client.post(
        f"/student/applications/opportunity/{opportunity.opportunity_id}/apply"
    )

    assert response.status_code == 302

    assert Application.query.filter_by(
        student_id=student.student_id,
        opportunity_id=opportunity.opportunity_id
    ).first() is None


def test_student_can_view_own_applications(
    client, student, cv, opportunity
):
    login_student(client, student)

    application = Application(
        student_id=student.student_id,
        opportunity_id=opportunity.opportunity_id,
        cv_id=cv.cv_id,
        status=ApplicationStatus.SUBMITTED,
    )
    db.session.add(application)
    db.session.commit()

    response = client.get("/student/applications/")

    assert response.status_code == 200
    assert b"Python Developer" in response.data


def test_student_can_withdraw_own_application(
    client, student, cv, opportunity
):
    login_student(client, student)

    application = Application(
        student_id=student.student_id,
        opportunity_id=opportunity.opportunity_id,
        cv_id=cv.cv_id,
        status=ApplicationStatus.SUBMITTED,
    )
    db.session.add(application)
    db.session.commit()

    response = client.post(
        f"/student/applications/{application.application_id}/withdraw"
    )

    assert response.status_code == 302

    db.session.refresh(application)
    assert application.status == ApplicationStatus.WITHDRAWN


def test_student_cannot_withdraw_accepted_application(
    client, student, cv, opportunity
):
    login_student(client, student)

    application = Application(
        student_id=student.student_id,
        opportunity_id=opportunity.opportunity_id,
        cv_id=cv.cv_id,
        status=ApplicationStatus.ACCEPTED,
    )
    db.session.add(application)
    db.session.commit()

    response = client.post(
        f"/student/applications/{application.application_id}/withdraw"
    )

    assert response.status_code == 302

    db.session.refresh(application)
    assert application.status == ApplicationStatus.ACCEPTED


def test_employer_accepts_application_and_notifies_student(
    client, student, company, cv, opportunity
):
    application = Application(
        student_id=student.student_id,
        opportunity_id=opportunity.opportunity_id,
        cv_id=cv.cv_id,
        status=ApplicationStatus.SUBMITTED,
    )
    db.session.add(application)
    db.session.commit()

    login_employer(client, company)

    response = client.post(
        f"/student/applications/{application.application_id}/accept"
    )

    assert response.status_code == 302

    db.session.refresh(application)
    assert application.status == ApplicationStatus.ACCEPTED

    notification = Notification.query.filter_by(
        user_id=student.user_id,
        notification_type=NotificationType.APPLICATION_UPDATE,
    ).first()

    assert notification is not None


def test_student_can_view_notifications(
    client, student, notification
):
    login_student(client, student)

    response = client.get("/notifications/")

    assert response.status_code == 200
    assert b"Your application status has been updated." in response.data


def test_student_can_mark_notification_as_read(
    client, student, notification
):
    login_student(client, student)

    response = client.post(
        f"/notifications/{notification.notification_id}/read"
    )

    assert response.status_code == 302

    db.session.refresh(notification)
    assert notification.read_at is not None


def test_student_cannot_mark_another_users_notification_as_read(
    client, student, notification, company
):
    login_employer(client, company)

    response = client.post(
        f"/notifications/{notification.notification_id}/read"
    )

    assert response.status_code == 404

    db.session.refresh(notification)
    assert notification.read_at is None

def test_employer_rejects_application_and_notifies_student(
    client, student, company, cv, opportunity
):
    application = Application(
        student_id=student.student_id,
        opportunity_id=opportunity.opportunity_id,
        cv_id=cv.cv_id,
        status=ApplicationStatus.SUBMITTED,
    )
    db.session.add(application)
    db.session.commit()

    login_employer(client, company)

    response = client.post(
        f"/employer/applications/{application.application_id}/reject"
    )

    assert response.status_code == 302

    db.session.refresh(application)
    assert application.status == ApplicationStatus.REJECTED

    notification = Notification.query.filter_by(
        user_id=student.user_id,
        notification_type=NotificationType.APPLICATION_UPDATE,
    ).first()

    assert notification is not None
    assert notification.message == "Your application has been rejected."


def test_employer_can_view_and_mark_own_notifications(
    client, company
):
    notification = Notification(
        user_id=company.user_id,
        message="A new application has been submitted.",
        notification_type=NotificationType.APPLICATION_UPDATE,
    )
    db.session.add(notification)
    db.session.commit()

    login_employer(client, company)

    response = client.get("/notifications/")

    assert response.status_code == 200
    assert b"A new application has been submitted." in response.data

    response = client.post(
        f"/notifications/{notification.notification_id}/read"
    )

    assert response.status_code == 302

    db.session.refresh(notification)
    assert notification.read_at is not None
