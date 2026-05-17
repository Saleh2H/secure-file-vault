from fastapi import APIRouter, Depends, File, UploadFile, status
from sqlmodel import Session

from app.database import get_session
from app.dependencies import get_current_user
from app.models.stored_file import StoredFile
from app.models.user import User
from app.schemas.files import StoredFileRead
from app.services.file_storage import save_upload_file


router = APIRouter(prefix="/files", tags=["files"])


@router.post(
    "/upload",
    response_model=StoredFileRead,
    status_code=status.HTTP_201_CREATED,
)
def upload_file(
    file: UploadFile = File(...),
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> StoredFile:
    saved_file = save_upload_file(file)

    stored_file = StoredFile(
        owner_id=current_user.id,
        original_filename=saved_file.original_filename,
        stored_filename=saved_file.stored_filename,
        content_type=saved_file.content_type,
        size_bytes=saved_file.size_bytes,
        storage_path=saved_file.storage_path,
    )
    session.add(stored_file)
    session.commit()
    session.refresh(stored_file)

    return stored_file
