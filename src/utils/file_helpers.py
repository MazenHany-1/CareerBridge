import os
import zipfile

from werkzeug.utils import secure_filename


ALLOWED_EXTENSIONS = {"pdf", "docx"}
MAX_FILE_SIZE = 5 * 1024 * 1024


def is_allowed_file(filename):
    """Check whether the file has an allowed extension."""
    if not filename or "." not in filename:
        return False

    extension = filename.rsplit(".", 1)[1].lower()
    return extension in ALLOWED_EXTENSIONS


def validate_file(file):
    """Validate the uploaded CV file."""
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
    """Return a safe version of the uploaded filename."""
    return secure_filename(filename)