"""Tests for Jobs and Applications API endpoints.

NOTE: These tests depend on the routers being wired into the FastAPI app
via router.py (Task 3). They will fail with 404 until that integration
is complete.
"""

from fastapi.testclient import TestClient

from aperio.database import init_db
from aperio.main import app

client = TestClient(app)


def setup_module():
    init_db()


# ---------------------------------------------------------------------------
# Jobs
# ---------------------------------------------------------------------------
def test_create_job():
    resp = client.post("/api/jobs", json={"url": "https://greenhouse.io/jobs/123"})
    assert resp.status_code == 201
    data = resp.json()
    assert data["id"] is not None
    assert data["url"] == "https://greenhouse.io/jobs/123"


def test_create_job_with_details():
    resp = client.post(
        "/api/jobs",
        json={
            "url": "https://lever.co/jobs/789",
            "title": "Backend Engineer",
            "company": "Acme Corp",
            "location": "Remote",
        },
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["title"] == "Backend Engineer"
    assert data["company"] == "Acme Corp"
    assert data["location"] == "Remote"


def test_get_job():
    create_resp = client.post(
        "/api/jobs", json={"url": "https://greenhouse.io/jobs/get-test"}
    )
    job_id = create_resp.json()["id"]
    resp = client.get(f"/api/jobs/{job_id}")
    assert resp.status_code == 200
    assert resp.json()["url"] == "https://greenhouse.io/jobs/get-test"


def test_get_job_not_found():
    resp = client.get("/api/jobs/99999")
    assert resp.status_code == 404


# ---------------------------------------------------------------------------
# Applications
# ---------------------------------------------------------------------------
def test_create_application():
    profile = client.post(
        "/api/profiles", json={"name": "Jane", "email": "j@x.com"}
    ).json()
    job = client.post(
        "/api/jobs", json={"url": "https://greenhouse.io/jobs/456"}
    ).json()
    resp = client.post(
        "/api/applications",
        json={"job_id": job["id"], "profile_id": profile["id"]},
    )
    assert resp.status_code == 201
    data = resp.json()
    assert data["status"] == "queued"
    assert data["job_id"] == job["id"]
    assert data["profile_id"] == profile["id"]


def test_list_applications():
    resp = client.get("/api/applications")
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_get_application():
    # Create prerequisite records
    profile = client.post(
        "/api/profiles", json={"name": "Bob", "email": "bob@x.com"}
    ).json()
    job = client.post(
        "/api/jobs", json={"url": "https://lever.co/jobs/get-app-test"}
    ).json()
    app_resp = client.post(
        "/api/applications",
        json={"job_id": job["id"], "profile_id": profile["id"]},
    )
    app_id = app_resp.json()["id"]

    resp = client.get(f"/api/applications/{app_id}")
    assert resp.status_code == 200
    assert resp.json()["id"] == app_id


def test_get_application_not_found():
    resp = client.get("/api/applications/99999")
    assert resp.status_code == 404


def test_patch_application():
    # Create prerequisite records
    profile = client.post(
        "/api/profiles", json={"name": "Alice", "email": "alice@x.com"}
    ).json()
    job = client.post(
        "/api/jobs", json={"url": "https://lever.co/jobs/patch-test"}
    ).json()
    app_resp = client.post(
        "/api/applications",
        json={"job_id": job["id"], "profile_id": profile["id"]},
    )
    app_id = app_resp.json()["id"]

    resp = client.patch(
        f"/api/applications/{app_id}",
        json={"status": "submitted", "notes": "Applied via portal"},
    )
    assert resp.status_code == 200
    data = resp.json()
    assert data["status"] == "submitted"
    assert data["notes"] == "Applied via portal"
    # Ensure other fields were not clobbered
    assert data["job_id"] == job["id"]


def test_patch_application_not_found():
    resp = client.patch("/api/applications/99999", json={"status": "failed"})
    assert resp.status_code == 404
