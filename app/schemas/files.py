from datetime import datetime

from sqlmodel import SQLModel


class StoredFileRead(SQLModel):
    id: int
    owner_id: int
    original_filename: str
    stored_filename: str
    content_type: str | None
    size_bytes: int
    storage_path: str
    created_at: datetime
