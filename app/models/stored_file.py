from datetime import datetime, timezone
from typing import TYPE_CHECKING

from sqlmodel import Field, Relationship, SQLModel

if TYPE_CHECKING:
    from app.models.share_link import ShareLink
    from app.models.user import User


class StoredFile(SQLModel, table=True):
    id: int | None = Field(default=None, primary_key=True)
    owner_id: int = Field(foreign_key="user.id", index=True)
    original_filename: str
    stored_filename: str = Field(index=True, unique=True)
    content_type: str | None = None
    size_bytes: int
    storage_path: str
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))

    owner: "User" = Relationship(back_populates="files")
    share_links: list["ShareLink"] = Relationship(back_populates="file")
