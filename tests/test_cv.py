
from io import BytesIO
import os
import zipfile

from werkzeug.datastructures import FileStorage

from src.extensions import db
from src.models.cv import CV
from src.controllers.cv_controller import CVController


def make_file(filename, content=b"test cv content"):
    return FileStorage(
        stream=BytesIO(content),
        filename=filename
    )


def make_valid_docx():
    """Create a minimal valid DOCX-like ZIP structure for testing."""
    content = BytesIO()

    with zipfile.ZipFile(content, "w") as docx:
        docx.writestr(
            "[Content_Types].xml",
            "<Types></Types>"
        )
        docx.writestr(
            "word/document.xml",
            "<document></document>"
        )

    content.seek(0)
    return content.getvalue()


def get_stored_path(app, cv):
    project_root = os.path.abspath(
        os.path.join(app.root_path, "..")
    )

    return os.path.abspath(
        os.path.join(project_root, cv.file_path)
    )


def login_as(client, user_id):
    """Log in a test user through the session."""
    with client.session_transaction() as session:
        session["user_id"] = user_id


def upload_test_cv(student):
    """Upload a valid PDF for route tests."""
    file = make_file(
        "resume.pdf",
        b"%PDF-1.4\nTest PDF content"
    )

    success, message = CVController.upload_cv(
        student.student_id,
        file
    )

    assert success is True, message


def test_upload_pdf_success(app, student):
    file = make_file(
        "resume.pdf",
        b"%PDF-1.4\nTest PDF content"
    )

    success, message = CVController.upload_cv(
        student.student_id,
        file
    )

    assert success is True

    cv = CV.query.filter_by(
        student_id=student.student_id
    ).first()

    assert cv is not None
    assert cv.file_type == "pdf"
    assert os.path.isfile(get_stored_path(app, cv))


def test_reject_invalid_extension(student):
    file = make_file("resume.exe")

    success, message = CVController.upload_cv(
        student.student_id,
        file
    )

    assert success is False
    assert "PDF and DOCX" in message


def test_reject_file_over_5mb(student):
    content = b"x" * (5 * 1024 * 1024 + 1)
    file = make_file("large.pdf", content)

    success, message = CVController.upload_cv(
        student.student_id,
        file
    )

    assert success is False
    assert "5 MB" in message


def test_replace_existing_cv(app, student):
    first_file = make_file(
        "old.pdf",
        b"%PDF-1.4\nOld PDF content"
    )

    success, _ = CVController.upload_cv(
        student.student_id,
        first_file
    )

    assert success is True

    old_cv = CV.query.filter_by(
        student_id=student.student_id
    ).first()

    old_id = old_cv.cv_id
    old_path = get_stored_path(app, old_cv)

    second_file = make_file(
        "new.docx",
        make_valid_docx()
    )

    success, _ = CVController.upload_cv(
        student.student_id,
        second_file
    )

    assert success is True

    updated_cv = CV.query.filter_by(
        student_id=student.student_id
    ).first()

    assert updated_cv.cv_id == old_id
    assert updated_cv.file_name == "new.docx"
    assert updated_cv.file_type == "docx"
    assert os.path.isfile(get_stored_path(app, updated_cv))
    assert not os.path.exists(old_path)

    assert CV.query.filter_by(
        student_id=student.student_id
    ).count() == 1


def test_reject_fake_pdf(student):
    file = make_file(
        "fake.pdf",
        b"This is not a PDF"
    )

    success, message = CVController.upload_cv(
        student.student_id,
        file
    )

    assert success is False
    assert "valid PDF" in message


def test_reject_fake_docx(student):
    file = make_file(
        "fake.docx",
        b"This is not a DOCX"
    )

    success, message = CVController.upload_cv(
        student.student_id,
        file
    )

    assert success is False
    assert "corrupted or invalid" in message


# CV View and Download Tests

def test_student_can_view_own_cv(app, student):
    upload_test_cv(student)

    client = app.test_client()
    login_as(client, student.user_id)

    response = client.get("/student/cv/view")

    assert response.status_code == 200
    assert response.mimetype == "application/pdf"
    assert response.headers["Content-Disposition"].startswith("inline")
    assert b"Test PDF content" in response.data


def test_student_can_download_own_cv(app, student):
    upload_test_cv(student)

    client = app.test_client()
    login_as(client, student.user_id)

    response = client.get("/student/cv/download")

    assert response.status_code == 200
    assert response.mimetype == "application/pdf"
    assert response.headers["Content-Disposition"].startswith("attachment")
    assert b"Test PDF content" in response.data


def test_anonymous_user_cannot_view_cv(app, student):
    upload_test_cv(student)

    client = app.test_client()

    response = client.get("/student/cv/view")

    assert response.status_code == 401


def test_employer_cannot_download_student_cv(app, student, company):
    upload_test_cv(student)

    client = app.test_client()
    login_as(client, company.user_id)

    response = client.get("/student/cv/download")

    assert response.status_code == 401


def test_student_cannot_access_another_students_cv(app, student):
    upload_test_cv(student)

    from src.models import User, StudentProfile
    from src.models.enums import UserRole

    other_user = User(
        name="Another Student",
        email="another@student.com",
        password_hash="test-hash",
        role=UserRole.STUDENT,
    )
    db.session.add(other_user)
    db.session.flush()

    other_student = StudentProfile(
        user_id=other_user.user_id
    )
    db.session.add(other_student)
    db.session.commit()

    client = app.test_client()
    login_as(client, other_user.user_id)

    response = client.get("/student/cv/view")

    assert response.status_code == 404


def test_view_cv_returns_404_when_file_is_missing(app, student):
    upload_test_cv(student)

    cv = CV.query.filter_by(
        student_id=student.student_id
    ).first()

    stored_path = get_stored_path(app, cv)
    os.remove(stored_path)

    client = app.test_client()
    login_as(client, student.user_id)

    response = client.get("/student/cv/view")

    assert response.status_code == 404


def test_view_cv_rejects_path_outside_upload_folder(app, student):
    upload_test_cv(student)

    cv = CV.query.filter_by(
        student_id=student.student_id
    ).first()

    cv.file_path = "../../outside.pdf"
    db.session.commit()

    client = app.test_client()
    login_as(client, student.user_id)

    response = client.get("/student/cv/view")

    assert response.status_code == 404
