"""
End-to-end test: create profile -> create job -> run pipeline (mocked LLM + Playwright) -> approve
"""
from unittest.mock import patch

from fastapi.testclient import TestClient

from aperio.database import init_db
from aperio.main import app

client = TestClient(app)


def setup_module():
    init_db()


MOCK_PIPELINE_RESULT = {
    "submission_package": {
        "resume": "Tailored resume for Software Engineer at Acme",
        "cover_letter": "Dear Hiring Manager, I am excited...",
        "ats_answers": {"Why us?": "Because Acme builds amazing things."},
        "profile_snapshot": {},
    },
    "confidence_scores": {"resume_tailored": 0.90, "cover_letter": 0.82, "Why us?": 0.78},
    "low_confidence_fields": [],
    "requires_human_input": False,
    "resume_tailored": "Tailored resume for Software Engineer at Acme",
    "cover_letter": "Dear Hiring Manager, I am excited...",
}


def test_full_application_flow():
    # 1. Create profile
    profile = client.post("/api/profiles", json={
        "name": "Jane Doe",
        "email": "jane@example.com",
        "phone": "555-1234",
        "location": "San Francisco, CA",
        "skills": ["Python", "SQL", "FastAPI"],
        "experience_json": [{"title": "Software Engineer", "company": "Prev Co", "bullets": ["Built APIs"]}],
    }).json()
    assert profile["id"] is not None

    # 2. Create job
    job = client.post("/api/jobs", json={"url": "https://greenhouse.io/jobs/999"}).json()
    assert job["id"] is not None

    # 3. Run pipeline (mocked)
    with patch("aperio.api.pipeline.run_pipeline", return_value=MOCK_PIPELINE_RESULT):
        result = client.post("/api/pipeline/run", json={
            "job_id": job["id"],
            "profile_id": profile["id"],
        }).json()

    assert result["status"] == "previewing"
    app_id = result["application_id"]

    # 4. Fetch application and verify package
    application = client.get(f"/api/applications/{app_id}").json()
    assert application["submission_package_json"]["resume"] == "Tailored resume for Software Engineer at Acme"

    # 5. Approve (mock Navigator so it doesn't launch a real browser)
    with patch("aperio.api.pipeline.threading"):
        approved = client.post(f"/api/pipeline/{app_id}/approve", json={}).json()
    assert approved["status"] == "submitted"

    # 6. Verify final status
    final = client.get(f"/api/applications/{app_id}").json()
    assert final["status"] == "submitted"
