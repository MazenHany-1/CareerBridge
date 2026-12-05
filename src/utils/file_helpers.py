
import os
import zipfile
import uuid

from werkzeug.utils import secure_filename


UPLOAD_FOLDER = os.path.join(
    os.path.dirname(os.path.dirname(__file__)),
    "uploads"
)

ALLOWED_EXTENSIONS = {"pdf", "docx"}
ALLOWED_IMAGE_EXTENSIONS = {"png", "jpg", "jpeg", "webp"}
MAX_FILE_SIZE = 5 * 1024 * 1024


def is_allowed_file(filename):
    if not filename or "." not in filename:
        return False

    extension = filename.rsplit(".", 1)[1].lower()
    return extension in ALLOWED_EXTENSIONS


def validate_file(file):
    if file is None or not file.filename:
        return False, "Please select a file."

    if not is_allowed_file(file.filename):
        return False, "Only PDF and DOCX files are allowed."

    file.seek(0, os.SEEK_END)
    file_size = file.tell()
    file.seek(0)

    if file_size == 0:
        return False, "The uploaded file is empty."

    if file_size > MAX_FILE_SIZE:
        return False, "File size must not exceed 5 MB."

    extension = file.filename.rsplit(".", 1)[1].lower()

    try:
        if extension == "pdf":
            signature = file.stream.read(5)

            if signature != b"%PDF-":
                return False, "The uploaded file is not a valid PDF."

        elif extension == "docx":
            with zipfile.ZipFile(file.stream) as docx:
                required_files = {
                    "[Content_Types].xml",
                    "word/document.xml"
                }

                if not required_files.issubset(set(docx.namelist())):
                    return False, "The uploaded file is not a valid DOCX."

    except (zipfile.BadZipFile, OSError, ValueError):
        return False, "The uploaded file is corrupted or invalid."

    finally:
        file.stream.seek(0)

    return True, "File is valid."


def get_safe_filename(filename):
    return secure_filename(filename)


# Image upload helpers from main
def allowed_file(filename):
    if not filename or "." not in filename:
        return False

    extension = filename.rsplit(".", 1)[1].lower()
    return extension in ALLOWED_IMAGE_EXTENSIONS


def save_uploaded_image(file):
    if not file or not file.filename:
        return None

    if not allowed_file(file.filename):
        raise ValueError("Invalid image format.")

    os.makedirs(UPLOAD_FOLDER, exist_ok=True)

    original_name = secure_filename(file.filename)

    if not original_name or "." not in original_name:
        raise ValueError("Invalid image filename.")

    extension = original_name.rsplit(".", 1)[1].lower()
    filename = f"{uuid.uuid4().hex}.{extension}"

    file.save(os.path.join(UPLOAD_FOLDER, filename))

    return filename
