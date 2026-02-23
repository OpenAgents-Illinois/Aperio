"""Pipeline API -- run the agent graph and approve submissions."""

import threading
import uuid
from datetime import datetime, timezone
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

from aperio.agents.graph import run_pipeline
from aperio.database import Application, Job, Profile, SessionLocal
from aperio.navigator.runner import NavigatorRunner

router = APIRouter(prefix="/pipeline", tags=["pipeline"])


# ---------------------------------------------------------------------------
# Dependency
# ---------------------------------------------------------------------------
def get_db():
    """Yield a database session, ensuring it is closed after use."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Pydantic schemas
# ---------------------------------------------------------------------------
class RunRequest(BaseModel):
    job_id: int
    profile_id: int


class ApproveRequest(BaseModel):
    """Optional human overrides applied before final submission."""

    resume_tailored: Optional[str] = None
    cover_letter: Optional[str] = None
    ats_answers: Optional[dict] = None


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
@router.post("/run")
def run(payload: RunRequest, db: Session = Depends(get_db)):
    """Execute the full agent pipeline for a job + profile pair.

    Creates an Application record, runs the pipeline, and stores results.
    The application status transitions: queued -> running -> previewing.
    On failure the status reverts to queued with an error log.
    """
    job = db.query(Job).filter(Job.id == payload.job_id).first()
    profile = db.query(Profile).filter(Profile.id == payload.profile_id).first()
    if not job or not profile:
        raise HTTPException(status_code=404, detail="Job or profile not found")

    run_id = str(uuid.uuid4())
    application = Application(
        job_id=job.id, profile_id=profile.id, status="running"
    )
    db.add(application)
    db.commit()
    db.refresh(application)

    profile_dict = {
        "name": profile.name,
        "email": profile.email,
        "phone": profile.phone,
        "location": profile.location,
        "linkedin_url": profile.linkedin_url,
        "skills": profile.skills,
        "experience_json": profile.experience_json,
        "education_json": profile.education_json,
        "preferences_json": profile.preferences_json,
        "resume_path": profile.resume_path or "",
        "additional_info": profile.additional_info or "",
    }

    try:
        result = run_pipeline(
            job_url=job.url, profile=profile_dict, run_id=run_id
        )

        # Write extracted title/company back to the Job record
        jd_parsed = result.get("jd_parsed", {})
        if jd_parsed.get("title") and not job.title:
            job.title = jd_parsed["title"]
        if jd_parsed.get("company") and not job.company:
            job.company = jd_parsed["company"]

        application.status = "previewing"
        application.submission_package_json = result.get(
            "submission_package", {}
        )
        application.confidence_report_json = result.get(
            "confidence_scores", {}
        )
        application.resume_version = result.get("resume_tailored", "")
        application.cover_letter_version = result.get("cover_letter", "")
        db.commit()
    except Exception as exc:
        application.status = "queued"
        application.error_log = str(exc)
        db.commit()
        raise HTTPException(status_code=500, detail=str(exc))

    return {
        "application_id": application.id,
        "status": application.status,
        "requires_human_input": result.get("requires_human_input", False),
        "low_confidence_fields": result.get("low_confidence_fields", []),
        "confidence_scores": result.get("confidence_scores", {}),
    }


@router.post("/{app_id}/approve")
def approve(
    app_id: int,
    body: ApproveRequest,
    db: Session = Depends(get_db),
):
    """Approve a previewing application, launch the Navigator to fill the
    form on the ATS site, and mark as submitted."""
    application = (
        db.query(Application).filter(Application.id == app_id).first()
    )
    if not application:
        raise HTTPException(status_code=404, detail="Application not found")

    job = db.query(Job).filter(Job.id == application.job_id).first()
    profile = db.query(Profile).filter(Profile.id == application.profile_id).first()

    human_overrides = body.model_dump(exclude_none=True)
    application.human_overrides_json = human_overrides

    # Merge overrides into submission package
    pkg = dict(application.submission_package_json or {})
    if human_overrides.get("resume_tailored"):
        pkg["resume"] = human_overrides["resume_tailored"]
    if human_overrides.get("cover_letter"):
        pkg["cover_letter"] = human_overrides["cover_letter"]
    if human_overrides.get("ats_answers"):
        pkg.setdefault("ats_answers", {}).update(human_overrides["ats_answers"])

    # Build profile dict for Navigator field mapping
    profile_dict = {}
    if profile:
        profile_dict = {
            "name": profile.name,
            "email": profile.email,
            "phone": profile.phone,
            "location": profile.location,
            "linkedin_url": profile.linkedin_url,
            "resume_path": profile.resume_path or "",
            "additional_info": profile.additional_info or "",
        }

    # Mark as submitted immediately so the UI updates
    application.status = "submitted"
    application.submitted_at = datetime.now(timezone.utc)
    db.commit()

    # Launch Navigator in a background thread so the API responds instantly
    # and the user sees a Chrome window pop up alongside the UI
    job_url = job.url if job else ""

    def _run_navigator():
        runner = NavigatorRunner(
            submission_package=pkg,
            confidence_scores=dict(application.confidence_report_json or {}),
            job_url=job_url,
        )
        nav_result = runner.run(profile=profile_dict, headless=False)

        # Save the navigator log back to the DB
        nav_db = SessionLocal()
        try:
            app_record = nav_db.query(Application).filter(Application.id == app_id).first()
            if app_record:
                app_record.notes = "\n".join(nav_result.get("log", []))
                nav_db.commit()
        finally:
            nav_db.close()

    thread = threading.Thread(target=_run_navigator, daemon=True)
    thread.start()

    return {
        "status": "submitted",
        "application_id": app_id,
    }
