
import os
import zipfile
import xml.etree.ElementTree as ET

from abc import ABC, abstractmethod

from flask import current_app
from werkzeug.utils import secure_filename


class CVValidationStrategy(ABC):
    """Interface for validating a CV file format."""

    @abstractmethod
    def validate(self, file):
        pass


class PDFValidationStrategy(CVValidationStrategy):

    def validate(self, file):
        if file is None or not file.filename:
            return False, "Please select a file."

        if not secure_filename(file.filename):
            return False, "Invalid filename."

        stream = file.stream

        try:
            stream.seek(0, os.SEEK_END)
            size = stream.tell()
            stream.seek(0)

            if size == 0:
                return False, "The uploaded file is empty."

            max_size = int(current_app.config.get(
                "MAX_CONTENT_LENGTH", 5 * 1024 * 1024
            ))

            if size > max_size:
                return False, "File size must not exceed 5 MB."

            header = stream.read(8)
            if not header.startswith(b"%PDF-"):
                return False, "The uploaded file is not a valid PDF."

            return True, "File is valid."

        except (OSError, ValueError):
            return False, "The uploaded file is corrupted or invalid."

        finally:
            stream.seek(0)


class DOCXValidationStrategy(CVValidationStrategy):

    def validate(self, file):
        if file is None or not file.filename:
            return False, "Please select a file."

        if not secure_filename(file.filename):
            return False, "Invalid filename."

        stream = file.stream

        try:
            stream.seek(0, os.SEEK_END)
            size = stream.tell()
            stream.seek(0)

            if size == 0:
                return False, "The uploaded file is empty."

            max_size = int(current_app.config.get(
                "MAX_CONTENT_LENGTH", 5 * 1024 * 1024
            ))

            if size > max_size:
                return False, "File size must not exceed 5 MB."

            if not zipfile.is_zipfile(stream):
                return False, "The uploaded DOCX file is corrupted or invalid."

            stream.seek(0)

            with zipfile.ZipFile(stream, "r") as docx:
                required_files = {
                    "[Content_Types].xml",
                    "word/document.xml",
                }

                if not required_files.issubset(set(docx.namelist())):
                    return False, "The uploaded DOCX file is corrupted or invalid."

                total_size = sum(
                    item.file_size for item in docx.infolist()
                )

                if total_size > 25 * 1024 * 1024:
                    return False, "DOCX file contains excessive data."

                if docx.testzip() is not None:
                    return False, "The uploaded DOCX file is corrupted or invalid."

                for xml_name in required_files:
                    try:
                        ET.fromstring(docx.read(xml_name))
                    except (ET.ParseError, KeyError):
                        return False, "The DOCX file contains invalid XML."

            return True, "File is valid."

        except (OSError, ValueError, zipfile.BadZipFile):
            return False, "The uploaded DOCX file is corrupted or invalid."

        finally:
            stream.seek(0)


class CVFileValidator:
    """Selects the appropriate validation strategy."""

    def __init__(self):
        self.strategies = {
            "pdf": PDFValidationStrategy(),
            "docx": DOCXValidationStrategy(),
        }

    def validate(self, file):
        if file is None or not file.filename:
            return False, "Please select a file."

        filename = secure_filename(file.filename)

        if not filename or "." not in filename:
            return False, "Invalid filename."

        extension = filename.rsplit(".", 1)[1].lower()

        strategy = self.strategies.get(extension)

        if strategy is None:
            return False, "Only PDF and DOCX files are allowed."

        return strategy.validate(file)
