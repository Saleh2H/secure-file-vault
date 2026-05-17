from datetime import datetime

from sqlmodel import SQLModel


class ShareLinkRead(SQLModel):
    id: int
    file_id: int
    token: str
    expires_at: datetime
    created_at: datetime
    is_active: bool
    public_download_path: str
