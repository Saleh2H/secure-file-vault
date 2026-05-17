# Secure File Vault

Secure File Vault is a backend-focused FastAPI project for private file storage and temporary public file sharing. Users can register, log in, upload files, manage only their own files, and create expiring share links for selected downloads.

## Why This Project Exists

This project demonstrates backend engineering skills beyond basic CRUD. It combines authentication, user-owned resources, file upload/download handling, database-backed metadata, disk-based file storage, permission checks, expiring public links, and automated tests in a clean Python API.

## Features

- User registration and login with JWT authentication
- Password hashing with bcrypt through Passlib
- Private file upload for authenticated users
- File metadata stored in SQLite with SQLModel
- Actual uploaded files stored on disk in `uploads/`
- Owner-only file listing, metadata access, download, and delete
- Temporary public share links generated with secure random tokens
- Public download through valid share links
- Expired and inactive share links rejected
- Pytest coverage for authentication, permissions, upload/download flows, deletion, and share-link behavior

Files are private by default. Authenticated users can only access files they own. Share links are temporary public access tokens, and expired links stop working.

## Tech Stack

- Python
- FastAPI
- SQLModel
- SQLite
- Uvicorn
- JWT with `python-jose`
- Passlib with bcrypt
- Pytest
- python-multipart

## Project Structure

```text
app/
  main.py
  config.py
  database.py
  dependencies.py
  models/
    user.py
    stored_file.py
    share_link.py
  routers/
    auth.py
    files.py
    public_share.py
    share_links.py
  schemas/
    auth.py
    files.py
    share_links.py
  services/
    security.py
    file_storage.py
tests/
uploads/
README.md
requirements.txt
.gitignore
```

## How To Run Locally

Create and activate a virtual environment:

```bash
python -m venv .venv
```

On Windows PowerShell:

```powershell
.\.venv\Scripts\Activate.ps1
```

Install dependencies:

```bash
pip install -r requirements.txt
```

Run the API:

```bash
uvicorn app.main:app --reload
```

Open the interactive API docs:

```text
http://127.0.0.1:8000/docs
```

## Environment Variables

The app works locally with defaults, but these values can be configured:

```text
SECRET_KEY=change-this-secret-key-in-production
ACCESS_TOKEN_EXPIRE_MINUTES=30
SHARE_LINK_EXPIRE_HOURS=24
```

For real deployments, use a strong `SECRET_KEY` from environment configuration.

## API Overview

| Method | Endpoint | Description |
| --- | --- | --- |
| `GET` | `/health` | Health check |
| `POST` | `/auth/register` | Register a user |
| `POST` | `/auth/login` | Log in and receive a JWT |
| `GET` | `/auth/me` | Get the current authenticated user |
| `POST` | `/files/upload` | Upload a private file |
| `GET` | `/files` | List the current user's files |
| `GET` | `/files/{file_id}` | Get metadata for an owned file |
| `GET` | `/files/{file_id}/download` | Download an owned file |
| `DELETE` | `/files/{file_id}` | Delete an owned file |
| `POST` | `/files/{file_id}/share-links` | Create a temporary share link |
| `GET` | `/share/{token}` | Public download through a valid share token |

## Example Workflow

1. Register a user with `POST /auth/register`.
2. Log in with `POST /auth/login`.
3. Copy the returned `access_token`.
4. In Swagger UI, click `Authorize` and paste the token value.
5. Upload a file with `POST /files/upload`.
6. List your files with `GET /files`.
7. Download privately with `GET /files/{file_id}/download`.
8. Create a temporary public link with `POST /files/{file_id}/share-links`.
9. Download publicly with `GET /share/{token}` until the link expires.

## Testing

Run the full test suite:

```bash
pytest
```

Tests use an isolated in-memory SQLite database and temporary upload directories, so they do not pollute the development database or `uploads/` folder.

Current coverage includes:

- Health check
- Registration, login, duplicate-email rejection, and current-user lookup
- Authenticated file upload and upload rejection without login
- Owner-only file listing, metadata, download, and delete
- Cross-user file access rejection
- Share-link creation and cross-user share-link rejection
- Public share download with valid, invalid, expired, inactive, and missing-file cases

## Security Notes

- Passwords are hashed; plaintext passwords are never stored.
- JWTs protect private API routes.
- File ownership is checked before returning metadata, downloading, or deleting private files.
- Users receive `404 Not Found` for files they do not own, reducing information leakage.
- Original filenames are stored as metadata only; disk filenames are UUID-based.
- Share tokens are generated with Python's `secrets` module.
- Share links expire using UTC datetime comparison.

## Future Improvements

- React frontend
- Folders
- File rename
- Storage usage limits
- Disable or delete share links
- Download count
- PostgreSQL
- Docker
- Deployment
- Cloud object storage such as S3

## Resume Bullets

- Built a secure FastAPI file vault with JWT authentication, user-owned file storage, and temporary public share links.
- Implemented file upload and download workflows with database-backed metadata, disk storage, ownership checks, and expiration-based access control.
- Wrote Pytest coverage for authentication, file permissions, upload/download flows, deletion, and expired share-link behavior.
