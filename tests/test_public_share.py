from datetime import datetime, timedelta, timezone
from pathlib import Path

from fastapi.testclient import TestClient
from sqlmodel import Session, select

from app.models.share_link import ShareLink
from tests.helpers import create_share_link, register_and_login, upload_test_file


def get_share_link(session: Session, token: str) -> ShareLink:
    share_link = session.exec(
        select(ShareLink).where(ShareLink.token == token)
    ).first()
    assert share_link is not None
    return share_link


def test_public_user_can_download_file_with_valid_share_token(
    client: TestClient,
) -> None:
    owner_token = register_and_login(client, "owner@example.com")
    uploaded_file = upload_test_file(
        client,
        owner_token,
        filename="shared.txt",
        content=b"public share bytes",
    )
    share_link = create_share_link(client, owner_token, uploaded_file["id"])

    response = client.get(f"/share/{share_link['token']}")

    assert response.status_code == 200
    assert response.content == b"public share bytes"
    assert "shared.txt" in response.headers["content-disposition"]


def test_invalid_share_token_fails(client: TestClient) -> None:
    response = client.get("/share/not-a-real-token")

    assert response.status_code == 404


def test_expired_share_token_fails(
    client: TestClient,
    session: Session,
) -> None:
    owner_token = register_and_login(client, "owner@example.com")
    uploaded_file = upload_test_file(client, owner_token)
    share_link_data = create_share_link(client, owner_token, uploaded_file["id"])
    share_link = get_share_link(session, share_link_data["token"])
    share_link.expires_at = datetime.now(timezone.utc) - timedelta(minutes=1)
    session.add(share_link)
    session.commit()

    response = client.get(f"/share/{share_link_data['token']}")

    assert response.status_code == 410


def test_inactive_share_token_fails(
    client: TestClient,
    session: Session,
) -> None:
    owner_token = register_and_login(client, "owner@example.com")
    uploaded_file = upload_test_file(client, owner_token)
    share_link_data = create_share_link(client, owner_token, uploaded_file["id"])
    share_link = get_share_link(session, share_link_data["token"])
    share_link.is_active = False
    session.add(share_link)
    session.commit()

    response = client.get(f"/share/{share_link_data['token']}")

    assert response.status_code == 403


def test_share_link_fails_if_physical_file_is_missing(
    client: TestClient,
) -> None:
    owner_token = register_and_login(client, "owner@example.com")
    uploaded_file = upload_test_file(client, owner_token)
    share_link = create_share_link(client, owner_token, uploaded_file["id"])
    Path(uploaded_file["storage_path"]).unlink()

    response = client.get(f"/share/{share_link['token']}")

    assert response.status_code == 404
