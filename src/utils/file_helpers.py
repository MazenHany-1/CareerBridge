
import os
import uuid
import zipfile
from werkzeug.utils import secure_filename

UPLOAD_FOLDER = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "uploads"
)

ALLOWED_EXTENSIONS = {"pdf", "docx"}
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}


def allowed_file(filename):
    return (
        bool(filename)
        and "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_EXTENSIONS
    )


def allowed_image_file(filename):
    return (
        bool(filename)
        and "." in filename
        and filename.rsplit(".", 1)[1].lower() in ALLOWED_IMAGE_EXTENSIONS
    )


def save_uploaded_image(file, upload_folder=None):
    if not file or not file.filename:
        return None

    if not allowed_image_file(file.filename):
        raise ValueError("Only PNG, JPG, JPEG and WEBP images are allowed.")

    original_name = secure_filename(file.filename)

    if not original_name or "." not in original_name:
        raise ValueError("Invalid image filename.")

    extension = original_name.rsplit(".", 1)[1].lower()
    destination = upload_folder or UPLOAD_FOLDER

    os.makedirs(destination, exist_ok=True)

    filename = f"{uuid.uuid4().hex}.{extension}"
    file_path = os.path.join(destination, filename)

    file.save(file_path)

    return filename


def save_uploaded_cv(file, upload_folder=None):
    if not file or not file.filename:
        raise ValueError("Please select a CV file.")

    if not allowed_file(file.filename):
        raise ValueError("Only PDF and DOCX files are allowed.")

    original_name = secure_filename(file.filename)

    if not original_name or "." not in original_name:
        raise ValueError("Invalid CV filename.")

    extension = original_name.rsplit(".", 1)[1].lower()
    destination = upload_folder or UPLOAD_FOLDER

    os.makedirs(destination, exist_ok=True)

    filename = f"{uuid.uuid4().hex}.{extension}"
    file_path = os.path.join(destination, filename)

    file.save(file_path)

    return filename


def extract_zip_file(zip_path, destination):
    os.makedirs(destination, exist_ok=True)

    with zipfile.ZipFile(zip_path, "r") as zip_ref:
        zip_ref.extractall(destination)

    return destination
