from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.models.share_link import ShareLink
from tests.helpers import (
    auth_header,
    register_and_login,
    upload_test_file,
)


def test_file_owner_can_create_share_link(
    client: TestClient,
    session: Session,
) -> None:
    token = register_and_login(client, "owner@example.com")
    uploaded_file = upload_test_file(client, token)

    response = client.post(
        f"/files/{uploaded_file['id']}/share-links",
        headers=auth_header(token),
    )

    assert response.status_code == 201
    data = response.json()
    assert data["file_id"] == uploaded_file["id"]
    assert data["token"]
    assert data["expires_at"]
    assert data["is_active"] is True
    assert data["public_download_path"] == f"/share/{data['token']}"

    stored_link = session.exec(
        select(ShareLink).where(ShareLink.token == data["token"])
    ).first()
    assert stored_link is not None
    assert stored_link.file_id == uploaded_file["id"]


def test_unauthenticated_user_cannot_create_share_link(
    client: TestClient,
) -> None:
    response = client.post("/files/1/share-links")

    assert response.status_code == 401


def test_user_cannot_create_share_link_for_another_users_file(
    client: TestClient,
) -> None:
    owner_token = register_and_login(client, "owner@example.com")
    other_token = register_and_login(client, "other@example.com")
    uploaded_file = upload_test_file(client, owner_token)

    response = client.post(
        f"/files/{uploaded_file['id']}/share-links",
        headers=auth_header(other_token),
    )

    assert response.status_code == 404


def test_created_share_link_is_active_by_default(client: TestClient) -> None:
    token = register_and_login(client, "owner@example.com")
    uploaded_file = upload_test_file(client, token)

    response = client.post(
        f"/files/{uploaded_file['id']}/share-links",
        headers=auth_header(token),
    )

    assert response.status_code == 201
    assert response.json()["is_active"] is True


def test_created_share_links_use_unique_tokens(client: TestClient) -> None:
    token = register_and_login(client, "owner@example.com")
    uploaded_file = upload_test_file(client, token)

    first_response = client.post(
        f"/files/{uploaded_file['id']}/share-links",
        headers=auth_header(token),
    )
    second_response = client.post(
        f"/files/{uploaded_file['id']}/share-links",
        headers=auth_header(token),
    )

    assert first_response.status_code == 201
    assert second_response.status_code == 201
    assert first_response.json()["token"] != second_response.json()["token"]
