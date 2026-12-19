
import os
import uuid

from flask import current_app, send_file


class CVStorageAdapter:
    """Adapter that handles CV file storage and retrieval."""

    @staticmethod
    def get_upload_folder():
        upload_folder = current_app.config["UPLOAD_FOLDER"]

        if not os.path.isabs(upload_folder):
            project_root = os.path.abspath(
                os.path.join(current_app.root_path, "..")
            )
            upload_folder = os.path.join(
                project_root, upload_folder
            )

        upload_folder = os.path.realpath(upload_folder)
        os.makedirs(upload_folder, exist_ok=True)

        return upload_folder

    @staticmethod
    def resolve_path(file_path):
        if not file_path:
            return None

        upload_folder = CVStorageAdapter.get_upload_folder()
        project_root = os.path.abspath(
            os.path.join(current_app.root_path, "..")
        )

        if os.path.isabs(file_path):
            absolute_path = os.path.realpath(file_path)
        elif os.path.basename(file_path) == file_path:
            absolute_path = os.path.realpath(
                os.path.join(upload_folder, file_path)
            )
        else:
            absolute_path = os.path.realpath(
                os.path.join(project_root, file_path)
            )

        try:
            if os.path.commonpath(
                [upload_folder, absolute_path]
            ) != upload_folder:
                return None
        except ValueError:
            return None

        return absolute_path

    @staticmethod
    def save(file, extension):
        upload_folder = CVStorageAdapter.get_upload_folder()

        filename = f"{uuid.uuid4().hex}.{extension}"
        file_path = os.path.join(upload_folder, filename)

        file.save(file_path)

        if not os.path.isfile(file_path):
            raise OSError("CV file was not saved.")

        file_size = os.path.getsize(file_path)

        if file_size == 0:
            CVStorageAdapter.delete(file_path)
            raise ValueError("Uploaded file is empty.")

        max_size = int(current_app.config.get(
            "MAX_CONTENT_LENGTH", 5 * 1024 * 1024
        ))

        if file_size > max_size:
            CVStorageAdapter.delete(file_path)
            raise ValueError("CV file exceeds the 5 MB limit.")

        return file_path, file_size

    @staticmethod
    def exists(file_path):
        safe_path = CVStorageAdapter.resolve_path(file_path)

        return bool(safe_path and os.path.isfile(safe_path))

    @staticmethod
    def delete(file_path):
        if not file_path:
            return

        safe_path = CVStorageAdapter.resolve_path(file_path)

        if safe_path and os.path.isfile(safe_path):
            os.remove(safe_path)

    @staticmethod
    def download(file_path, file_name, file_type, as_attachment=False):
        safe_path = CVStorageAdapter.resolve_path(file_path)

        if not safe_path or not os.path.isfile(safe_path):
            return None

        extension = os.path.splitext(safe_path)[1].lower()

        allowed_types = {
            ".pdf": "application/pdf",
            ".docx": (
                "application/vnd.openxmlformats-officedocument."
                "wordprocessingml.document"
            ),
        }

        if extension not in allowed_types:
            return None

        if extension != f".{file_type.lower()}":
            return None

        return send_file(
            safe_path,
            mimetype=allowed_types[extension],
            as_attachment=as_attachment,
            download_name=file_name,
            conditional=True,
        )
