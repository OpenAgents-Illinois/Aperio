"""SQLAlchemy database models and session factory for Aperio."""

from datetime import datetime, timezone

from sqlalchemy import (
    Column,
    DateTime,
    ForeignKey,
    Integer,
    String,
    Text,
    create_engine,
)
from sqlalchemy.orm import DeclarativeBase, sessionmaker
from sqlalchemy.pool import StaticPool
from sqlalchemy.types import JSON

from aperio.config import settings

# In-memory SQLite requires StaticPool so every connection shares the same
# database.  Without this, each connection from the pool gets its own
# (empty) in-memory database, which breaks tests that use TestClient.
_engine_kwargs: dict = {"connect_args": {"check_same_thread": False}}
if settings.database_url == "sqlite://":
    _engine_kwargs["poolclass"] = StaticPool

engine = create_engine(settings.database_url, **_engine_kwargs)
SessionLocal = sessionmaker(bind=engine)


def _utcnow() -> datetime:
    return datetime.now(timezone.utc)


class Base(DeclarativeBase):
    pass


# ---------------------------------------------------------------------------
# Profile
# ---------------------------------------------------------------------------
class Profile(Base):
    __tablename__ = "profiles"

    id = Column(Integer, primary_key=True)
    name = Column(String, nullable=False)
    email = Column(String)
    phone = Column(String)
    linkedin_url = Column(String)
    location = Column(String)
    resume_json = Column(JSON, default=dict)
    experience_json = Column(JSON, default=list)
    education_json = Column(JSON, default=list)
    skills = Column(JSON, default=list)
    certifications_json = Column(JSON, default=list)
    preferences_json = Column(JSON, default=dict)
    resume_path = Column(String, nullable=True)
    additional_info = Column(Text, nullable=True)
    created_at = Column(DateTime, default=_utcnow)
    updated_at = Column(DateTime, default=_utcnow, onupdate=_utcnow)


# ---------------------------------------------------------------------------
# Job
# ---------------------------------------------------------------------------
class Job(Base):
    __tablename__ = "jobs"

    id = Column(Integer, primary_key=True)
    url = Column(String, nullable=False)
    title = Column(String)
    company = Column(String)
    ats_type = Column(String)
    jd_raw = Column(Text)
    jd_parsed_json = Column(JSON, default=dict)
    requirements_json = Column(JSON, default=dict)
    salary_range = Column(String)
    location = Column(String)
    remote_type = Column(String)
    deadline = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=_utcnow)


# ---------------------------------------------------------------------------
# Application
# ---------------------------------------------------------------------------
class Application(Base):
    __tablename__ = "applications"

    id = Column(Integer, primary_key=True)
    job_id = Column(Integer, ForeignKey("jobs.id"), nullable=False)
    profile_id = Column(Integer, ForeignKey("profiles.id"), nullable=False)
    status = Column(String, default="queued")
    tracker_status = Column(String, nullable=True)
    submission_package_json = Column(JSON, default=dict)
    resume_version = Column(Text, nullable=True)
    cover_letter_version = Column(Text, nullable=True)
    human_overrides_json = Column(JSON, default=dict)
    confidence_report_json = Column(JSON, default=dict)
    error_log = Column(Text, nullable=True)
    notes = Column(Text, nullable=True)
    preview_approved_at = Column(DateTime, nullable=True)
    submitted_at = Column(DateTime, nullable=True)
    last_tracked_at = Column(DateTime, nullable=True)
    created_at = Column(DateTime, default=_utcnow)


# ---------------------------------------------------------------------------
# Agent Run
# ---------------------------------------------------------------------------
class AgentRun(Base):
    __tablename__ = "agent_runs"

    id = Column(Integer, primary_key=True)
    application_id = Column(Integer, ForeignKey("applications.id"), nullable=False)
    run_id = Column(String)
    node_name = Column(String)
    input_snapshot_json = Column(JSON, default=dict)
    output_snapshot_json = Column(JSON, default=dict)
    duration_ms = Column(Integer, nullable=True)
    error = Column(Text, nullable=True)
    created_at = Column(DateTime, default=_utcnow)


# ---------------------------------------------------------------------------
# Init helper
# ---------------------------------------------------------------------------
def init_db() -> None:
    """Create all tables if they do not already exist."""
    Base.metadata.create_all(bind=engine)
