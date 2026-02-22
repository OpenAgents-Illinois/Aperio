"""Jobs API router -- CRUD endpoints for job postings."""

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, status
from pydantic import BaseModel, ConfigDict
from sqlalchemy.orm import Session

from aperio.database import Job, SessionLocal

router = APIRouter(prefix="/jobs", tags=["jobs"])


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
class JobCreate(BaseModel):
    url: str
    title: Optional[str] = None
    company: Optional[str] = None
    ats_type: Optional[str] = None
    jd_raw: Optional[str] = None
    jd_parsed_json: Optional[dict] = None
    requirements_json: Optional[dict] = None
    salary_range: Optional[str] = None
    location: Optional[str] = None
    remote_type: Optional[str] = None
    deadline: Optional[datetime] = None


class JobRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    url: str
    title: Optional[str] = None
    company: Optional[str] = None
    ats_type: Optional[str] = None
    jd_raw: Optional[str] = None
    jd_parsed_json: Optional[dict] = None
    requirements_json: Optional[dict] = None
    salary_range: Optional[str] = None
    location: Optional[str] = None
    remote_type: Optional[str] = None
    deadline: Optional[datetime] = None
    created_at: Optional[datetime] = None


# ---------------------------------------------------------------------------
# Endpoints
# ---------------------------------------------------------------------------
@router.post("", response_model=JobRead, status_code=status.HTTP_201_CREATED)
def create_job(payload: JobCreate, db: Session = Depends(get_db)):
    """Create a new job posting."""
    job = Job(**payload.model_dump(exclude_none=True))
    db.add(job)
    db.commit()
    db.refresh(job)
    return job


@router.get("/{job_id}", response_model=JobRead)
def get_job(job_id: int, db: Session = Depends(get_db)):
    """Retrieve a job by ID."""
    job = db.query(Job).filter(Job.id == job_id).first()
    if job is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND, detail="Job not found"
        )
    return job
