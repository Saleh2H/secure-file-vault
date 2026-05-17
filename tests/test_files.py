from pathlib import Path

from fastapi.testclient import TestClient
from sqlmodel import Session

from app.models.stored_file import StoredFile
from tests.helpers import auth_header, register_and_login, upload_test_file


def test_authenticated_user_can_upload_file(client: TestClient) -> None:
    token = register_and_login(client)

    response = client.post(
        "/files/upload",
        headers=auth_header(token),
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
        headers=auth_header(token),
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
        headers=auth_header(token),
        files={"file": ("notes.txt", b"hello vault", "text/plain")},
    )

    storage_path = Path(response.json()["storage_path"])

    assert storage_path.exists()
    assert storage_path.read_bytes() == b"hello vault"


def test_user_can_list_their_own_files(client: TestClient) -> None:
    token = register_and_login(client)
    uploaded_file = upload_test_file(client, token)

    response = client.get("/files", headers=auth_header(token))

    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["id"] == uploaded_file["id"]


def test_user_cannot_see_another_users_files(client: TestClient) -> None:
    first_token = register_and_login(client, "first@example.com")
    second_token = register_and_login(client, "second@example.com")
    first_file = upload_test_file(client, first_token)

    list_response = client.get(
        "/files",
        headers=auth_header(second_token),
    )
    metadata_response = client.get(
        f"/files/{first_file['id']}",
        headers=auth_header(second_token),
    )

    assert list_response.status_code == 200
    assert list_response.json() == []
    assert metadata_response.status_code == 404


def test_user_can_get_their_own_file_metadata(client: TestClient) -> None:
    token = register_and_login(client)
    uploaded_file = upload_test_file(client, token)

    response = client.get(
        f"/files/{uploaded_file['id']}",
        headers=auth_header(token),
    )

    assert response.status_code == 200
    assert response.json()["id"] == uploaded_file["id"]
    assert response.json()["original_filename"] == uploaded_file["original_filename"]


def test_user_can_download_their_own_file(client: TestClient) -> None:
    token = register_and_login(client)
    uploaded_file = upload_test_file(
        client,
        token,
        filename="download.txt",
        content=b"download me",
    )

    response = client.get(
        f"/files/{uploaded_file['id']}/download",
        headers=auth_header(token),
    )

    assert response.status_code == 200
    assert response.content == b"download me"
    assert "download.txt" in response.headers["content-disposition"]


def test_user_cannot_download_another_users_file(client: TestClient) -> None:
    first_token = register_and_login(client, "first@example.com")
    second_token = register_and_login(client, "second@example.com")
    first_file = upload_test_file(client, first_token)

    response = client.get(
        f"/files/{first_file['id']}/download",
        headers=auth_header(second_token),
    )

    assert response.status_code == 404


def test_user_can_delete_their_own_file(
    client: TestClient,
    session: Session,
) -> None:
    token = register_and_login(client)
    uploaded_file = upload_test_file(client, token)
    storage_path = Path(uploaded_file["storage_path"])

    response = client.delete(
        f"/files/{uploaded_file['id']}",
        headers=auth_header(token),
    )

    assert response.status_code == 200
    assert response.json() == {"message": "File deleted successfully"}
    assert session.get(StoredFile, uploaded_file["id"]) is None
    assert not storage_path.exists()


def test_user_cannot_delete_another_users_file(client: TestClient) -> None:
    first_token = register_and_login(client, "first@example.com")
    second_token = register_and_login(client, "second@example.com")
    first_file = upload_test_file(client, first_token)
    storage_path = Path(first_file["storage_path"])

    response = client.delete(
        f"/files/{first_file['id']}",
        headers=auth_header(second_token),
    )

    assert response.status_code == 404
    assert storage_path.exists()
