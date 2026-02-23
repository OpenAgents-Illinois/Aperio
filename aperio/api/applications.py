"""Applications API router -- CRUD endpoints for job applications."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from aperio.database import Application, Job, SessionLocal

router = APIRouter(prefix="/applications", tags=["applications"])


# ---------------------------------------------------------------------------
# Dependencies
# ---------------------------------------------------------------------------
def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


# ---------------------------------------------------------------------------
# Pydantic schemas
# ---------------------------------------------------------------------------
class ApplicationCreate(BaseModel):
    job_id: int
    profile_id: int


class JobSummary(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    url: str
    title: Optional[str] = None
    company: Optional[str] = None
    ats_type: Optional[str] = None
    location: Optional[str] = None
    remote_type: Optional[str] = None


class ApplicationRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    job_id: int
    profile_id: int
    status: str
    tracker_status: Optional[str] = None
    job: Optional[JobSummary] = None
    submission_package_json: Optional[dict] = None
    resume_version: Optional[str] = None
    cover_letter_version: Optional[str] = None
    human_overrides_json: Optional[dict] = None
    confidence_report_json: Optional[dict] = None
    error_log: Optional[str] = None
    notes: Optional[str] = None
    preview_approved_at: Optional[datetime] = None
    submitted_at: Optional[datetime] = None
    last_tracked_at: Optional[datetime] = None
    created_at: Optional[datetime] = None


class ApplicationUpdate(BaseModel):
    status: Optional[str] = None
    tracker_status: Optional[str] = None
    notes: Optional[str] = None
    error_log: Optional[str] = None
    resume_version: Optional[str] = None
    cover_letter_version: Optional[str] = None
    submission_package_json: Optional[dict] = None
    human_overrides_json: Optional[dict] = None
    confidence_report_json: Optional[dict] = None


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
@router.post("", response_model=ApplicationRead, status_code=status.HTTP_201_CREATED)
def create_application(payload: ApplicationCreate, db: Session = Depends(get_db)):
    """Create a new application (status defaults to 'queued')."""
    application = Application(**payload.model_dump())
    db.add(application)
    db.commit()
    db.refresh(application)
    return application


def _with_job(application: Application, db: Session) -> dict:
    """Attach job summary to an application for the response."""
    data = {c.name: getattr(application, c.name) for c in Application.__table__.columns}
    job = db.query(Job).filter(Job.id == application.job_id).first()
    data["job"] = job
    return data


@router.get("", response_model=list[ApplicationRead])
def list_applications(db: Session = Depends(get_db)):
    """List all applications with job details."""
    apps = db.query(Application).order_by(Application.created_at.desc()).all()
    return [_with_job(app, db) for app in apps]


@router.get("/{app_id}", response_model=ApplicationRead)
def get_application(app_id: int, db: Session = Depends(get_db)):
    """Retrieve an application by ID with job details."""
    application = db.query(Application).filter(Application.id == app_id).first()
    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Application not found"
        )
    return _with_job(application, db)


@router.patch("/{app_id}", response_model=ApplicationRead)
def update_application(
    app_id: int, payload: ApplicationUpdate, db: Session = Depends(get_db)
):
    """Partial update of an application."""
    application = db.query(Application).filter(Application.id == app_id).first()
    if application is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Application not found"
        )
    updates = payload.model_dump(exclude_unset=True)
    for field, value in updates.items():
        setattr(application, field, value)
    db.commit()
    db.refresh(application)
    return application
