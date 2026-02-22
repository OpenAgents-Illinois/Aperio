"""Tests for the Profile CRUD API."""

import os

import pytest
from fastapi.testclient import TestClient

from aperio.database import Base, engine, init_db
from aperio.main import app


@pytest.fixture(autouse=True)
def _reset_db():
    """Drop and recreate all tables for each test."""
    Base.metadata.drop_all(bind=engine)
    init_db()


@pytest.fixture()
def client():
    """Provide a TestClient with lifespan events enabled."""
    with TestClient(app) as c:
        yield c


def test_create_and_get_profile(client):
    resp = client.post(
        "/api/profiles",
        json={
            "name": "Jane Doe",
            "email": "jane@example.com",
            "skills": ["Python", "SQL"],
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["id"] is not None
    assert data["name"] == "Jane Doe"
    assert data["email"] == "jane@example.com"
    assert data["skills"] == ["Python", "SQL"]

    resp2 = client.get(f"/api/profiles/{data['id']}")
    assert resp2.status_code == 200
    assert resp2.json()["name"] == "Jane Doe"


def test_update_profile(client):
    resp = client.post("/api/profiles", json={"name": "Bob"})
    assert resp.status_code == 201
    pid = resp.json()["id"]

    resp2 = client.put(
        f"/api/profiles/{pid}",
        json={"name": "Robert", "skills": ["Go"]},
    )
    assert resp2.status_code == 200
    assert resp2.json()["name"] == "Robert"
    assert resp2.json()["skills"] == ["Go"]


def test_get_nonexistent_profile(client):
    resp = client.get("/api/profiles/99999")
    assert resp.status_code == 404


def test_update_nonexistent_profile(client):
    resp = client.put("/api/profiles/99999", json={"name": "Ghost"})
    assert resp.status_code == 404


def test_list_profiles(client):
    client.post("/api/profiles", json={"name": "Alice"})
    client.post("/api/profiles", json={"name": "Bob"})

    resp = client.get("/api/profiles")
    assert resp.status_code == 200
    data = resp.json()
    assert len(data) == 2
    names = {p["name"] for p in data}
    assert names == {"Alice", "Bob"}


def test_resume_path_in_profile_response(client):
    resp = client.post("/api/profiles", json={"name": "Jane"})
    assert resp.status_code == 201
    assert "resume_path" in resp.json()
    assert resp.json()["resume_path"] is None


def test_set_resume_path_valid(client, tmp_path):
    resume = tmp_path / "resume.pdf"
    resume.write_bytes(b"fake pdf")
    resp = client.post("/api/profiles", json={"name": "Jane"})
    pid = resp.json()["id"]
    resp2 = client.put(f"/api/profiles/{pid}/resume-path", json={"resume_path": str(resume)})
    assert resp2.status_code == 200
    assert resp2.json()["resume_path"] == str(resume)

    resp3 = client.get(f"/api/profiles/{pid}")
    assert resp3.json()["resume_path"] == str(resume)


def test_set_resume_path_file_not_found(client):
    resp = client.post("/api/profiles", json={"name": "Jane"})
    pid = resp.json()["id"]
    resp2 = client.put(f"/api/profiles/{pid}/resume-path", json={"resume_path": "/does/not/exist.pdf"})
    assert resp2.status_code == 400
    assert "not found" in resp2.json()["detail"].lower()


def test_set_resume_path_nonexistent_profile(client, tmp_path):
    resume = tmp_path / "resume.pdf"
    resume.write_bytes(b"fake pdf")
    resp = client.put("/api/profiles/99999/resume-path", json={"resume_path": str(resume)})
    assert resp.status_code == 404


def test_upload_resume_valid(client, tmp_path):
    """Upload a PDF file — saves it, updates profile.resume_path."""
    resp = client.post("/api/profiles", json={"name": "Jane"})
    pid = resp.json()["id"]

    pdf_bytes = b"%PDF-1.4 fake pdf content"
    resp2 = client.post(
        f"/api/profiles/{pid}/resume",
        files={"file": ("my_resume.pdf", pdf_bytes, "application/pdf")},
    )
    assert resp2.status_code == 200
    data = resp2.json()
    assert data["resume_path"] is not None
    assert "my_resume.pdf" in data["resume_path"]
    assert os.path.isfile(data["resume_path"])


def test_upload_resume_nonexistent_profile(client, tmp_path):
    pdf_bytes = b"%PDF-1.4 fake"
    resp = client.post(
        "/api/profiles/99999/resume",
        files={"file": ("resume.pdf", pdf_bytes, "application/pdf")},
    )
    assert resp.status_code == 404


def test_upload_resume_invalid_type(client):
    resp = client.post("/api/profiles", json={"name": "Jane"})
    pid = resp.json()["id"]
    resp2 = client.post(
        f"/api/profiles/{pid}/resume",
        files={"file": ("hack.exe", b"MZ\x90\x00", "application/octet-stream")},
    )
    assert resp2.status_code == 400
    assert "pdf" in resp2.json()["detail"].lower() or "docx" in resp2.json()["detail"].lower()
