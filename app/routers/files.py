from fastapi import APIRouter, Depends, File, HTTPException, UploadFile, status
from fastapi.responses import FileResponse
from sqlmodel import Session, select

from app.database import get_session
from app.dependencies import get_current_user
from app.models.stored_file import StoredFile
from app.models.user import User
from app.schemas.files import StoredFileRead
from app.services.file_storage import (
    delete_physical_file,
    ensure_physical_file_exists,
    save_upload_file,
)


router = APIRouter(prefix="/files", tags=["files"])


def get_file_or_404(file_id: int, session: Session) -> StoredFile:
    stored_file = session.get(StoredFile, file_id)
    if stored_file is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found",
        )

    return stored_file


def check_file_owner(stored_file: StoredFile, current_user: User) -> None:
    if stored_file.owner_id != current_user.id:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="File not found",
        )


def get_owned_file_or_404(
    file_id: int,
    current_user: User,
    session: Session,
) -> StoredFile:
    stored_file = get_file_or_404(file_id, session)
    check_file_owner(stored_file, current_user)
    return stored_file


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


@router.get("", response_model=list[StoredFileRead])
def list_my_files(
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> list[StoredFile]:
    statement = (
        select(StoredFile)
        .where(StoredFile.owner_id == current_user.id)
        .order_by(StoredFile.created_at.desc())
    )
    return list(session.exec(statement).all())


@router.get("/{file_id}", response_model=StoredFileRead)
def read_file_metadata(
    file_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> StoredFile:
    return get_owned_file_or_404(file_id, current_user, session)


@router.get("/{file_id}/download")
def download_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> FileResponse:
    stored_file = get_owned_file_or_404(file_id, current_user, session)
    path = ensure_physical_file_exists(stored_file.storage_path)

    return FileResponse(
        path=path,
        media_type=stored_file.content_type,
        filename=stored_file.original_filename,
    )


@router.delete("/{file_id}")
def delete_file(
    file_id: int,
    current_user: User = Depends(get_current_user),
    session: Session = Depends(get_session),
) -> dict[str, str]:
    stored_file = get_owned_file_or_404(file_id, current_user, session)
    storage_path = stored_file.storage_path

    session.delete(stored_file)
    session.commit()
    delete_physical_file(storage_path)

    return {"message": "File deleted successfully"}
