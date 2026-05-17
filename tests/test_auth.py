from fastapi.testclient import TestClient

from tests.helpers import auth_header, login_user, register_user


def test_register_user(client: TestClient) -> None:
    data = register_user(client)

    assert data["email"] == "user@example.com"
    assert data["is_active"] is True
    assert "id" in data
    assert "hashed_password" not in data


def test_register_user_rejects_duplicate_email(client: TestClient) -> None:
    register_user(client, "user@example.com")

    response = client.post(
        "/auth/register",
        json={"email": "USER@example.com", "password": "strongpassword"},
    )

    assert response.status_code == 400
    assert response.json()["detail"] == "Email is already registered"


def test_login_user(client: TestClient) -> None:
    register_user(client)
    token = login_user(client)

    assert token


def test_get_current_user_with_token(client: TestClient) -> None:
    register_user(client)
    token = login_user(client)

    response = client.get(
        "/auth/me",
        headers=auth_header(token),
    )

    assert response.status_code == 200
    assert response.json()["email"] == "user@example.com"


def test_protected_route_rejects_missing_token(client: TestClient) -> None:
    response = client.get("/auth/me")

    assert response.status_code == 401
