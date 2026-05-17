from pathlib import Path

import pytest
from fastapi.testclient import TestClient
from sqlalchemy.pool import StaticPool
from sqlmodel import Session, SQLModel, create_engine

from app.config import settings
from app.database import get_session
from app.main import app
from app.models.stored_file import StoredFile


@pytest.fixture(name="session")
def session_fixture() -> Session:
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    SQLModel.metadata.create_all(engine)

    with Session(engine) as session:
        yield session


@pytest.fixture(name="client")
def client_fixture(session: Session, tmp_path: Path) -> TestClient:
    original_upload_dir = settings.upload_dir
    settings.upload_dir = tmp_path

    def get_test_session():
        yield session

    app.dependency_overrides[get_session] = get_test_session

    with TestClient(app) as client:
        yield client

    app.dependency_overrides.clear()
    settings.upload_dir = original_upload_dir


def register_and_login(client: TestClient) -> str:
    credentials = {"email": "user@example.com", "password": "strongpassword"}
    client.post("/auth/register", json=credentials)
    response = client.post("/auth/login", json=credentials)
    return response.json()["access_token"]


def test_authenticated_user_can_upload_file(client: TestClient) -> None:
    token = register_and_login(client)

    response = client.post(
        "/files/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("resume.pdf", b"fake pdf content", "application/pdf")},
    )

    assert response.status_code == 201
    data = response.json()
    assert data["original_filename"] == "resume.pdf"
    assert data["content_type"] == "application/pdf"
    assert data["size_bytes"] == len(b"fake pdf content")
    assert data["stored_filename"] != "resume.pdf"


def test_unauthenticated_user_cannot_upload_file(client: TestClient) -> None:
    response = client.post(
        "/files/upload",
        files={"file": ("resume.pdf", b"fake pdf content", "application/pdf")},
    )

    assert response.status_code == 401


def test_uploaded_file_metadata_is_saved(
    client: TestClient,
    session: Session,
) -> None:
    token = register_and_login(client)

    response = client.post(
        "/files/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("notes.txt", b"hello vault", "text/plain")},
    )

    stored_file_id = response.json()["id"]
    stored_file = session.get(StoredFile, stored_file_id)

    assert stored_file is not None
    assert stored_file.original_filename == "notes.txt"
    assert stored_file.size_bytes == len(b"hello vault")


def test_actual_file_exists_on_disk_after_upload(client: TestClient) -> None:
    token = register_and_login(client)

    response = client.post(
        "/files/upload",
        headers={"Authorization": f"Bearer {token}"},
        files={"file": ("notes.txt", b"hello vault", "text/plain")},
    )

    storage_path = Path(response.json()["storage_path"])

    assert storage_path.exists()
    assert storage_path.read_bytes() == b"hello vault"
