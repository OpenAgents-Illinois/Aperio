"""Profile CRUD endpoints."""

from __future__ import annotations

import os
import shutil
from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, File, HTTPException, UploadFile
from pydantic import BaseModel
from sqlalchemy.orm import Session

from aperio.config import settings

from aperio.database import Profile, SessionLocal

router = APIRouter(prefix="/profiles", tags=["profiles"])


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
class ProfileCreate(BaseModel):
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    location: Optional[str] = None
    resume_json: Optional[dict] = None
    experience_json: Optional[list] = None
    education_json: Optional[list] = None
    skills: Optional[list[str]] = None
    certifications_json: Optional[list] = None
    preferences_json: Optional[dict] = None
    resume_path: Optional[str] = None
    additional_info: Optional[str] = None


class ProfileUpdate(BaseModel):
    name: Optional[str] = None
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    location: Optional[str] = None
    resume_json: Optional[dict] = None
    experience_json: Optional[list] = None
    education_json: Optional[list] = None
    skills: Optional[list[str]] = None
    certifications_json: Optional[list] = None
    preferences_json: Optional[dict] = None
    resume_path: Optional[str] = None
    additional_info: Optional[str] = None


class ResumePathUpdate(BaseModel):
    resume_path: str


class ProfileOut(BaseModel):
    id: int
    name: str
    email: Optional[str] = None
    phone: Optional[str] = None
    linkedin_url: Optional[str] = None
    location: Optional[str] = None
    resume_json: Optional[dict] = None
    experience_json: Optional[list] = None
    education_json: Optional[list] = None
    skills: Optional[list[str]] = None
    certifications_json: Optional[list] = None
    preferences_json: Optional[dict] = None
    resume_path: Optional[str] = None
    additional_info: Optional[str] = None
    created_at: Optional[datetime] = None
    updated_at: Optional[datetime] = None

    model_config = {"from_attributes": True}


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------
@router.get("", response_model=list[ProfileOut])
def list_profiles(db: Session = Depends(get_db)):
    """Return all profiles."""
    return db.query(Profile).all()


@router.post("", response_model=ProfileOut, status_code=201)
def create_profile(body: ProfileCreate, db: Session = Depends(get_db)):
    """Create a new profile."""
    profile = Profile(**body.model_dump(exclude_none=True))
    db.add(profile)
    db.commit()
    db.refresh(profile)
    return profile


@router.get("/{profile_id}", response_model=ProfileOut)
def get_profile(profile_id: int, db: Session = Depends(get_db)):
    """Return a single profile by ID."""
    profile = db.get(Profile, profile_id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    return profile


@router.put("/{profile_id}", response_model=ProfileOut)
def update_profile(
    profile_id: int, body: ProfileUpdate, db: Session = Depends(get_db)
):
    """Update an existing profile."""
    profile = db.get(Profile, profile_id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    for key, value in body.model_dump(exclude_none=True).items():
        setattr(profile, key, value)
    db.commit()
    db.refresh(profile)
    return profile


@router.put("/{profile_id}/resume-path", response_model=ProfileOut)
def set_resume_path(
    profile_id: int, body: ResumePathUpdate, db: Session = Depends(get_db)
):
    """Set the path to the user's resume file on disk."""
    profile = db.get(Profile, profile_id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Profile not found")
    if not os.path.isfile(body.resume_path):
        raise HTTPException(
            status_code=400,
            detail=f"File not found at path: {body.resume_path}",
        )
    profile.resume_path = body.resume_path
    db.commit()
    db.refresh(profile)
    return profile


ALLOWED_EXTENSIONS = {".pdf", ".docx"}


@router.post("/{profile_id}/resume", response_model=ProfileOut)
def upload_resume(
    profile_id: int,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
):
    """Upload a resume file (PDF or DOCX). Saves to disk and updates profile.resume_path."""
    profile = db.get(Profile, profile_id)
    if profile is None:
        raise HTTPException(status_code=404, detail="Profile not found")

    _, ext = os.path.splitext(file.filename or "")
    if ext.lower() not in ALLOWED_EXTENSIONS:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type '{ext}'. Only PDF and DOCX are accepted.",
        )

    os.makedirs(settings.resumes_dir, exist_ok=True)
    dest = os.path.join(settings.resumes_dir, f"profile_{profile_id}_{file.filename}")
    with open(dest, "wb") as f:
        shutil.copyfileobj(file.file, f)

    profile.resume_path = os.path.abspath(dest)
    db.commit()
    db.refresh(profile)
    return profile
