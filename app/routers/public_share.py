from datetime import datetime, timezone

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.responses import FileResponse
from sqlmodel import Session, select

from app.database import get_session
from app.models.share_link import ShareLink
from app.models.stored_file import StoredFile
from app.services.file_storage import ensure_physical_file_exists


router = APIRouter(prefix="/share", tags=["public-share"])


def as_utc(datetime_value: datetime) -> datetime:
    if datetime_value.tzinfo is None:
        return datetime_value.replace(tzinfo=timezone.utc)

    return datetime_value.astimezone(timezone.utc)


def is_share_link_expired(share_link: ShareLink) -> bool:
    return as_utc(share_link.expires_at) <= datetime.now(timezone.utc)


def get_valid_share_link(token: str, session: Session) -> ShareLink:
    share_link = session.exec(
        select(ShareLink).where(ShareLink.token == token)
    ).first()

    if share_link is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Share link not found",
        )

    if not share_link.is_active:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Share link is inactive",
        )

    if is_share_link_expired(share_link):
        raise HTTPException(
            status_code=status.HTTP_410_GONE,
            detail="Share link has expired",
        )

    return share_link


@router.get("/{token}")
def download_shared_file(
    token: str,
    session: Session = Depends(get_session),
) -> FileResponse:
    share_link = get_valid_share_link(token, session)
    stored_file = session.get(StoredFile, share_link.file_id)

    if stored_file is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Shared file not found",
        )

    path = ensure_physical_file_exists(stored_file.storage_path)

    return FileResponse(
        path=path,
        media_type=stored_file.content_type,
        filename=stored_file.original_filename,
    )
