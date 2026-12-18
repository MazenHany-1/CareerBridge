
import os
import uuid
import zipfile
import xml.etree.ElementTree as ET

from flask import current_app
from werkzeug.utils import secure_filename


UPLOAD_FOLDER = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "uploads"
)

ALLOWED_EXTENSIONS = {"pdf", "docx"}
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

MAX_FILE_SIZE = 5 * 1024 * 1024
MAX_DOCX_UNCOMPRESSED_SIZE = 25 * 1024 * 1024

IMAGE_SIGNATURES = {
    "png": lambda data: data.startswith(b"\x89PNG\r\n\x1a\n"),
    "jpg": lambda data: data.startswith(b"\xff\xd8\xff"),
    "jpeg": lambda data: data.startswith(b"\xff\xd8\xff"),
    "webp": lambda data: (
        len(data) >= 12
        and data[:4] == b"RIFF"
        and data[8:12] == b"WEBP"
    ),
}


def get_upload_folder():
    upload_folder = current_app.config.get(
        "UPLOAD_FOLDER",
        UPLOAD_FOLDER
    )

    if not os.path.isabs(upload_folder):
        project_root = os.path.abspath(
            os.path.join(current_app.root_path, "..")
        )
        upload_folder = os.path.join(project_root, upload_folder)

    upload_folder = os.path.realpath(upload_folder)
    os.makedirs(upload_folder, exist_ok=True)

    return upload_folder


def get_max_file_size():
    return int(
        current_app.config.get(
            "MAX_CONTENT_LENGTH",
            MAX_FILE_SIZE
        )
    )


def get_extension(filename):
    if not filename or "." not in filename:
        return ""

    return filename.rsplit(".", 1)[1].lower()


def get_safe_filename(filename):
    if not filename:
        return ""

    return secure_filename(filename)


def allowed_file(filename):
    return get_extension(filename) in ALLOWED_EXTENSIONS


def is_allowed_file(filename):
    return allowed_file(filename)


def allowed_image_file(filename):
    return get_extension(filename) in ALLOWED_IMAGE_EXTENSIONS


def validate_file(file):
    if file is None or not file.filename:
        return False, "Please select a CV file."

    safe_name = secure_filename(file.filename)

    if not safe_name or "." not in safe_name:
        return False, "Invalid filename."

    extension = get_extension(safe_name)

    if extension not in ALLOWED_EXTENSIONS:
        return False, "Only PDF and DOCX files are allowed."

    try:
        stream = file.stream

        stream.seek(0, os.SEEK_END)
        file_size = stream.tell()
        stream.seek(0)

        if file_size == 0:
            return False, "The uploaded file is empty."

        if file_size > get_max_file_size():
            return False, "File size must not exceed 5 MB."

        header = stream.read(8)
        stream.seek(0)

        if extension == "pdf":
            if not header.startswith(b"%PDF-"):
                return False, "The uploaded file is not a valid PDF."

        elif extension == "docx":
            if not zipfile.is_zipfile(stream):
                return False, (
                    "The uploaded DOCX file is corrupted or invalid."
                )

            stream.seek(0)

            with zipfile.ZipFile(stream, "r") as docx:
                required_files = {
                    "[Content_Types].xml",
                    "word/document.xml",
                }

                file_names = set(docx.namelist())

                if not required_files.issubset(file_names):
                    return False, "The uploaded file is not a valid DOCX."

                total_size = sum(
                    item.file_size for item in docx.infolist()
                )

                if total_size > MAX_DOCX_UNCOMPRESSED_SIZE:
                    return False, "DOCX file contains excessive data."

                if docx.testzip() is not None:
                    return False, "The DOCX file is corrupted."

                for xml_name in required_files:
                    try:
                        ET.fromstring(docx.read(xml_name))
                    except (ET.ParseError, KeyError):
                        return False, "The DOCX file contains invalid XML."

    except (OSError, ValueError, zipfile.BadZipFile):
        return False, "The uploaded file is corrupted or invalid."

    finally:
        try:
            file.stream.seek(0)
        except (AttributeError, OSError):
            pass

    return True, "File is valid."


def validate_image_file(file):
    if file is None or not file.filename:
        return False, "Please select an image."

    safe_name = secure_filename(file.filename)

    if not safe_name or "." not in safe_name:
        return False, "Invalid image filename."

    extension = get_extension(safe_name)

    if extension not in ALLOWED_IMAGE_EXTENSIONS:
        return False, "Unsupported image format."

    try:
        stream = file.stream

        stream.seek(0, os.SEEK_END)
        file_size = stream.tell()
        stream.seek(0)

        if file_size == 0:
            return False, "The image file is empty."

        if file_size > get_max_file_size():
            return False, "Image size must not exceed 5 MB."

        header = stream.read(12)
        stream.seek(0)

        if not IMAGE_SIGNATURES[extension](header):
            return False, "The image content does not match its extension."

    except (OSError, ValueError):
        return False, "The image file is corrupted or invalid."

    finally:
        try:
            file.stream.seek(0)
        except (AttributeError, OSError):
            pass

    return True, "Image is valid."


def _save_file(file, extension, upload_folder=None):
    destination = upload_folder or get_upload_folder()
    os.makedirs(destination, exist_ok=True)

    filename = f"{uuid.uuid4().hex}.{extension}"
    file_path = os.path.join(destination, filename)

    try:
        file.save(file_path)

        if not os.path.isfile(file_path):
            raise OSError("File was not saved.")

        return filename

    except Exception:
        if os.path.isfile(file_path):
            os.remove(file_path)

        raise


def save_uploaded_cv(file, upload_folder=None):
    is_valid, message = validate_file(file)

    if not is_valid:
        raise ValueError(message)

    safe_name = secure_filename(file.filename)
    extension = get_extension(safe_name)

    return _save_file(file, extension, upload_folder)


def save_uploaded_image(file, upload_folder=None):
    is_valid, message = validate_image_file(file)

    if not is_valid:
        raise ValueError(message)

    safe_name = secure_filename(file.filename)
    extension = get_extension(safe_name)

    return _save_file(file, extension, upload_folder)


def extract_zip_file(zip_path, destination):
    os.makedirs(destination, exist_ok=True)

    destination = os.path.realpath(destination)

    with zipfile.ZipFile(zip_path, "r") as zip_ref:

        for member in zip_ref.infolist():
            target = os.path.realpath(
                os.path.join(destination, member.filename)
            )

            if os.path.commonpath([destination, target]) != destination:
                raise ValueError("Invalid ZIP file path.")

        zip_ref.extractall(destination)

    return destination
