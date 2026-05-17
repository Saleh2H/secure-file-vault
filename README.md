# Secure File Vault

**Secure File Vault** is a backend-focused FastAPI project for private file storage and temporary public file sharing.

Users can register, log in, upload files, manage only their own files, download files securely, and generate expiring public share links for selected downloads.

**Status:** Backend MVP complete and tested.

This project is intentionally backend-focused. A React frontend may be added later, but the current version focuses on API design, authentication, file handling, access control, secure temporary sharing, and automated backend testing.

---

## Why This Project Exists

Secure File Vault was built as a resume-ready backend project to demonstrate skills beyond basic CRUD.

The project combines:

- JWT authentication
- user-owned resources
- file upload and download handling
- database-backed file metadata
- disk-based file storage
- permission checks
- secure public share tokens
- expiration-based access control
- automated testing with Pytest

Files are private by default. Authenticated users can only access files they own. Share links provide temporary public access, and expired or inactive links stop working.

---

## Core Backend Concepts Demonstrated

- FastAPI project structure
- SQLModel database models
- SQLite database integration
- JWT-based authentication
- Password hashing with bcrypt
- Protected API routes
- User-owned database resources
- Multipart file upload handling
- Separation of file metadata from physical file storage
- UUID-based disk filenames
- Owner-only access control
- Secure temporary public sharing
- UTC-based expiration checks
- Automated backend testing with Pytest

---

## Features

- User registration and login
- JWT-protected private routes
- Password hashing with Passlib and bcrypt
- Authenticated file upload
- File metadata stored in SQLite
- Actual uploaded files stored on disk
- Owner-only file listing
- Owner-only file metadata access
- Owner-only file downloads
- Owner-only file deletion
- Temporary public share links
- Secure random share tokens
- Public download through valid share links
- Expired and inactive share links rejected
- Pytest coverage for authentication, permissions, uploads, downloads, deletion, and share-link behavior

---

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

---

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