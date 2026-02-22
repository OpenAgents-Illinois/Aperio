"""Profile CRUD endpoints."""

from __future__ import annotations

from datetime import datetime
from typing import Optional

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel
from sqlalchemy.orm import Session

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
