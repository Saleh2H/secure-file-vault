from fastapi.testclient import TestClient


DEFAULT_PASSWORD = "strongpassword"


def auth_header(token: str) -> dict[str, str]:
    return {"Authorization": f"Bearer {token}"}


def register_user(
    client: TestClient,
    email: str = "user@example.com",
    password: str = DEFAULT_PASSWORD,
) -> dict:
    response = client.post(
        "/auth/register",
        json={"email": email, "password": password},
    )
    assert response.status_code == 201
    return response.json()


def login_user(
    client: TestClient,
    email: str = "user@example.com",
    password: str = DEFAULT_PASSWORD,
) -> str:
    response = client.post(
        "/auth/login",
        json={"email": email, "password": password},
    )
    assert response.status_code == 200
    return response.json()["access_token"]


def register_and_login(
    client: TestClient,
    email: str = "user@example.com",
    password: str = DEFAULT_PASSWORD,
) -> str:
    register_user(client, email, password)
    return login_user(client, email, password)


def upload_test_file(
    client: TestClient,
    token: str,
    filename: str = "notes.txt",
    content: bytes = b"hello vault",
    content_type: str = "text/plain",
) -> dict:
    response = client.post(
        "/files/upload",
        headers=auth_header(token),
        files={"file": (filename, content, content_type)},
    )
    assert response.status_code == 201
    return response.json()


def create_share_link(client: TestClient, token: str, file_id: int) -> dict:
    response = client.post(
        f"/files/{file_id}/share-links",
        headers=auth_header(token),
    )
    assert response.status_code == 201
    return response.json()
