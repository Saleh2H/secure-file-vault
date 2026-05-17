# Secure File Vault

Secure File Vault is a backend-focused Python project for secure file storage and sharing. The finished app will allow users to register, log in, upload files, manage their own files, download them securely, and create temporary public share links.

This repository is being built step by step. Phase 3 adds authenticated file uploads with metadata stored in SQLite and actual files stored on disk.

## Current Features

- FastAPI application setup
- `GET /health` health check endpoint
- SQLModel database setup
- SQLite configuration
- Prepared folders for future models, routers, and services
- Prepared `uploads/` directory for future file storage
- User registration with hashed passwords
- JSON login endpoint that returns a JWT access token
- Protected `GET /auth/me` endpoint
- Authenticated `POST /files/upload` endpoint
- Uploaded files saved on disk in `uploads/`
- Uploaded file metadata saved in SQLite
- Basic Pytest coverage for health and authentication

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
  routers/
    auth.py
    files.py
  schemas/
    auth.py
    files.py
  services/
    security.py
    file_storage.py
uploads/
tests/
README.md
requirements.txt
.gitignore
```

## Setup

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

## Run the App

```bash
uvicorn app.main:app --reload
```

The API will be available at:

```text
http://127.0.0.1:8000
```

## Health Check

Open this URL in a browser:

```text
http://127.0.0.1:8000/health
```

Expected response:

```json
{
  "status": "ok",
  "project": "Secure File Vault"
}
```

## Authentication Endpoints

Register a new user:

```http
POST /auth/register
```

Request body:

```json
{
  "email": "user@example.com",
  "password": "strongpassword"
}
```

Log in:

```http
POST /auth/login
```

Request body:

```json
{
  "email": "user@example.com",
  "password": "strongpassword"
}
```

Response:

```json
{
  "access_token": "jwt-token-value",
  "token_type": "bearer"
}
```

Get the current authenticated user:

```http
GET /auth/me
Authorization: Bearer jwt-token-value
```

## Manual Auth Test

Start the app:

```bash
uvicorn app.main:app --reload
```

Register:

```bash
curl -X POST http://127.0.0.1:8000/auth/register \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"user@example.com\",\"password\":\"strongpassword\"}"
```

Log in:

```bash
curl -X POST http://127.0.0.1:8000/auth/login \
  -H "Content-Type: application/json" \
  -d "{\"email\":\"user@example.com\",\"password\":\"strongpassword\"}"
```

Use the returned token:

```bash
curl http://127.0.0.1:8000/auth/me \
  -H "Authorization: Bearer jwt-token-value"
```

## File Upload

Upload a file as an authenticated user:

```http
POST /files/upload
Authorization: Bearer jwt-token-value
Content-Type: multipart/form-data
```

The request must include one form field named `file`.

The API stores:

- The actual uploaded file on disk in `uploads/`
- Metadata in SQLite, including owner, original filename, UUID-based stored filename, content type, size, storage path, and creation time

The app does not trust the original filename for disk storage. For example, `resume.pdf` is stored using a UUID-based filename while `resume.pdf` is kept only as metadata.

Manual upload example:

```bash
curl -X POST http://127.0.0.1:8000/files/upload \
  -H "Authorization: Bearer jwt-token-value" \
  -F "file=@resume.pdf"
```

## Run Tests

```bash
pytest
```

## Planned Phase 4

Phase 4 should add file management endpoints:

- List files for the current user only
- Download files owned by the current user
- Delete files owned by the current user
