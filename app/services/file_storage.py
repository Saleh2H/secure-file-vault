from pathlib import Path
from uuid import uuid4

from fastapi import UploadFile
from pydantic import BaseModel

from app.config import settings


class SavedFile(BaseModel):
    original_filename: str
    stored_filename: str
    content_type: str | None
    size_bytes: int
    storage_path: str


def get_original_filename(upload_file: UploadFile) -> str:
    filename = upload_file.filename or "uploaded_file"
    return filename.replace("\\", "/").split("/")[-1] or "uploaded_file"


def build_stored_filename(original_filename: str) -> str:
    suffix = Path(original_filename).suffix
    return f"{uuid4().hex}{suffix}"


def save_upload_file(upload_file: UploadFile) -> SavedFile:
    upload_dir = settings.upload_dir
    upload_dir.mkdir(parents=True, exist_ok=True)

    original_filename = get_original_filename(upload_file)
    stored_filename = build_stored_filename(original_filename)
    storage_path = upload_dir / stored_filename

    size_bytes = 0
    with storage_path.open("wb") as destination:
        while chunk := upload_file.file.read(1024 * 1024):
            size_bytes += len(chunk)
            destination.write(chunk)

    return SavedFile(
        original_filename=original_filename,
        stored_filename=stored_filename,
        content_type=upload_file.content_type,
        size_bytes=size_bytes,
        storage_path=str(storage_path),
    )
