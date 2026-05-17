from datetime import datetime, timedelta, timezone
from secrets import token_urlsafe

from fastapi import APIRouter, Depends, status
from sqlmodel import Session, select

from app.config import settings
from app.database import get_session
from app.dependencies import get_current_user
from app.models.share_link import ShareLink
from app.models.user import User
from app.routers.files import get_owned_file_or_404
from app.schemas.share_links import ShareLinkRead


router = APIRouter(prefix="/files/{file_id}/share-links", tags=["share-links"])


def generate_share_token(session: Session) -> str:
    while True:
        token = token_urlsafe(32)
        existing_link = session.exec(
            select(ShareLink).where(ShareLink.token == token)
        ).first()
        if existing_link is None:
            return token


@router.post("", response_model=ShareLinkRead, status_code=status.HTTP_201_CREATED)
def create_share_link(
    file_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> ShareLinkRead:
    stored_file = get_owned_file_or_404(file_id, current_user, session)
    expires_at = datetime.now(timezone.utc) + timedelta(
        hours=settings.share_link_expire_hours
    )

    share_link = ShareLink(
        file_id=stored_file.id,
        token=generate_share_token(session),
        expires_at=expires_at,
    )
    session.add(share_link)
    session.commit()
    session.refresh(share_link)

    return ShareLinkRead(
        id=share_link.id,
        file_id=share_link.file_id,
        token=share_link.token,
        expires_at=share_link.expires_at,
        created_at=share_link.created_at,
        is_active=share_link.is_active,
        public_download_path=f"/share/{share_link.token}",
    )
