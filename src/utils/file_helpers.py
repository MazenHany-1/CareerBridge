import os
import uuid
import zipfile
import xml.etree.ElementTree as ET

from flask import current_app
from werkzeug.utils import secure_filename

ALLOWED_EXTENSIONS = {"pdf", "docx"}
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}

MAX_FILE_SIZE = 5 * 1024 * 1024

MAX_DOCX_UNCOMPRESSED_SIZE = 25 * 1024 * 1024

IMAGE_SIGNATURES = {
    "png": lambda data: data.startswith(
        b"\x89PNG\r\n\x1a\n"
    ),
    "jpg": lambda data: data.startswith(b"\xff\xd8\xff"),
    "jpeg": lambda data: data.startswith(b"\xff\xd8\xff"),
    "webp": lambda data: (
        len(data) >= 12
        and data[:4] == b"RIFF"
        and data[8:12] == b"WEBP"
    ),
}


def get_upload_folder():
    """Get the configured upload folder."""
    upload_folder = current_app.config["UPLOAD_FOLDER"]

    if not os.path.isabs(upload_folder):
        project_root = os.path.abspath(
            os.path.join(current_app.root_path, "..")
        )
        upload_folder = os.path.join(
            project_root,
            upload_folder
        )

    upload_folder = os.path.realpath(upload_folder)

    os.makedirs(upload_folder, exist_ok=True)

    return upload_folder


def get_max_file_size():
    """Get the maximum allowed upload size."""
    return int(
        current_app.config.get(
            "MAX_CONTENT_LENGTH",
            MAX_FILE_SIZE
        )
    )


def get_extension(filename):
    """Return a lowercase file extension."""
    if not filename or "." not in filename:
        return ""

    return filename.rsplit(".", 1)[1].lower()


def is_allowed_file(filename):
    """Check whether a CV extension is allowed."""
    return get_extension(filename) in ALLOWED_EXTENSIONS


def validate_file(file):
    """Validate PDF and DOCX files by size and content."""

    if file is None or not file.filename:
        return False, "Please select a file."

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
                return False, "The uploaded DOCX file is invalid."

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
                        xml_data = docx.read(xml_name)
                        ET.fromstring(xml_data)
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


def get_safe_filename(filename):
    if not filename:
        return ""

    return secure_filename(filename)


def allowed_file(filename):
    return get_extension(filename) in ALLOWED_IMAGE_EXTENSIONS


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


def save_uploaded_image(file):
    is_valid, message = validate_image_file(file)

    if not is_valid:
        raise ValueError(message)

    safe_name = secure_filename(file.filename)
    extension = get_extension(safe_name)

    upload_folder = get_upload_folder()

    filename = f"{uuid.uuid4().hex}.{extension}"

    file_path = os.path.join(upload_folder, filename)

    try:
        file.save(file_path)

        if not os.path.isfile(file_path):
            raise OSError("Image file was not saved.")

        return filename

    except Exception:
        try:
            if os.path.isfile(file_path):
                os.remove(file_path)
        except OSError:
            current_app.logger.warning(
                exc_info=True
            )

        raise
