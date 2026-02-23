"""Tests for the Pipeline API -- run and approve endpoints."""

from unittest.mock import patch, MagicMock

from fastapi.testclient import TestClient

from aperio.database import init_db
from aperio.main import app

client = TestClient(app)


def setup_module():
    init_db()


MOCK_RESULT = {
    "submission_package": {
        "resume": "tailored",
        "cover_letter": "letter",
        "ats_answers": {},
        "profile_snapshot": {},
    },
    "confidence_scores": {"resume_tailored": 0.9},
    "low_confidence_fields": [],
    "requires_human_input": False,
    "resume_tailored": "tailored",
    "cover_letter": "letter",
}

MOCK_NAV_RESULT = {
    "success": True,
    "log": ["Launched browser", "Navigated", "Filled 3/5 fields"],
    "pause_reason": None,
    "fields_filled": 3,
    "fields_total": 5,
}


# ---------------------------------------------------------------------------
# POST /api/pipeline/run
# ---------------------------------------------------------------------------
def test_run_pipeline():
    profile = client.post(
        "/api/profiles", json={"name": "Jane", "email": "j@x.com", "skills": ["Python"]}
    ).json()
    job = client.post(
        "/api/jobs", json={"url": "https://greenhouse.io/jobs/123"}
    ).json()

    with patch("aperio.api.pipeline.run_pipeline") as mock_run:
        mock_run.return_value = MOCK_RESULT
        resp = client.post(
            "/api/pipeline/run",
            json={"job_id": job["id"], "profile_id": profile["id"]},
        )

    assert resp.status_code == 200
    data = resp.json()
    assert "application_id" in data
    assert data["status"] == "previewing"


def test_run_pipeline_missing_job():
    profile = client.post(
        "/api/profiles", json={"name": "Missing Job Test", "email": "m@x.com"}
    ).json()

    resp = client.post(
        "/api/pipeline/run",
        json={"job_id": 99999, "profile_id": profile["id"]},
    )
    assert resp.status_code == 404


def test_run_pipeline_missing_profile():
    job = client.post(
        "/api/jobs", json={"url": "https://greenhouse.io/jobs/missing-profile"}
    ).json()

    resp = client.post(
        "/api/pipeline/run",
        json={"job_id": job["id"], "profile_id": 99999},
    )
    assert resp.status_code == 404


def test_run_pipeline_error_sets_queued():
    profile = client.post(
        "/api/profiles", json={"name": "Error Test", "email": "e@x.com"}
    ).json()
    job = client.post(
        "/api/jobs", json={"url": "https://greenhouse.io/jobs/error-test"}
    ).json()

    with patch("aperio.api.pipeline.run_pipeline") as mock_run:
        mock_run.side_effect = RuntimeError("LLM timeout")
        resp = client.post(
            "/api/pipeline/run",
            json={"job_id": job["id"], "profile_id": profile["id"]},
        )

    assert resp.status_code == 500


# ---------------------------------------------------------------------------
# POST /api/pipeline/{app_id}/approve
# ---------------------------------------------------------------------------
def test_approve_pipeline():
    profile = client.post(
        "/api/profiles", json={"name": "Bob", "email": "b@x.com"}
    ).json()
    job = client.post(
        "/api/jobs", json={"url": "https://greenhouse.io/jobs/456"}
    ).json()

    with patch("aperio.api.pipeline.run_pipeline") as mock_run:
        mock_run.return_value = MOCK_RESULT
        result = client.post(
            "/api/pipeline/run",
            json={"job_id": job["id"], "profile_id": profile["id"]},
        ).json()

    with patch("aperio.api.pipeline.NavigatorRunner") as MockNav:
        MockNav.return_value.run.return_value = MOCK_NAV_RESULT
        with patch("aperio.api.pipeline.threading"):
            resp = client.post(
                f"/api/pipeline/{result['application_id']}/approve", json={}
            )

    assert resp.status_code == 200
    assert resp.json()["status"] == "submitted"


def test_approve_with_overrides():
    profile = client.post(
        "/api/profiles", json={"name": "Carol", "email": "c@x.com"}
    ).json()
    job = client.post(
        "/api/jobs", json={"url": "https://greenhouse.io/jobs/override-test"}
    ).json()

    with patch("aperio.api.pipeline.run_pipeline") as mock_run:
        mock_run.return_value = MOCK_RESULT
        result = client.post(
            "/api/pipeline/run",
            json={"job_id": job["id"], "profile_id": profile["id"]},
        ).json()

    overrides = {"resume_tailored": "manually edited resume"}
    with patch("aperio.api.pipeline.NavigatorRunner") as MockNav:
        MockNav.return_value.run.return_value = MOCK_NAV_RESULT
        with patch("aperio.api.pipeline.threading"):
            resp = client.post(
                f"/api/pipeline/{result['application_id']}/approve",
                json=overrides,
            )

    assert resp.status_code == 200
    assert resp.json()["status"] == "submitted"
    assert resp.json()["application_id"] == result["application_id"]


def test_approve_not_found():
    resp = client.post("/api/pipeline/99999/approve", json={})
    assert resp.status_code == 404
