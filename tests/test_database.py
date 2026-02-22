from aperio.database import Base, SessionLocal, Profile, Job, Application, AgentRun, init_db


def _reset():
    """Drop and recreate all tables for test isolation."""
    from aperio.database import engine

    Base.metadata.drop_all(bind=engine)
    init_db()


def test_tables_created():
    _reset()
    db = SessionLocal()
    try:
        profile = Profile(
            name="Jane Doe",
            email="jane@example.com",
            phone="555-1234",
            location="SF, CA",
            skills=["Python", "SQL"],
        )
        db.add(profile)
        db.commit()
        db.refresh(profile)
        assert profile.id is not None
        assert profile.name == "Jane Doe"
        assert profile.skills == ["Python", "SQL"]
    finally:
        db.close()


def test_job_and_application():
    _reset()
    db = SessionLocal()
    try:
        # Create a profile first so the FK reference is valid
        profile = Profile(name="Jane Doe", email="jane@example.com")
        db.add(profile)
        db.commit()
        db.refresh(profile)

        job = Job(url="https://greenhouse.io/jobs/123", title="Engineer", company="Acme")
        db.add(job)
        db.commit()
        db.refresh(job)

        app = Application(job_id=job.id, profile_id=profile.id)
        db.add(app)
        db.commit()
        db.refresh(app)
        assert app.status == "queued"
        assert app.job_id == job.id
    finally:
        db.close()


def test_agent_run():
    _reset()
    db = SessionLocal()
    try:
        profile = Profile(name="Test User", email="test@example.com")
        db.add(profile)
        db.commit()

        job = Job(url="https://lever.co/jobs/456", title="SRE", company="Beta")
        db.add(job)
        db.commit()

        app = Application(job_id=job.id, profile_id=profile.id)
        db.add(app)
        db.commit()
        db.refresh(app)

        run = AgentRun(
            application_id=app.id,
            run_id="run-abc-123",
            node_name="planner",
            input_snapshot_json={"resume": "..."},
            output_snapshot_json={"plan": "..."},
            duration_ms=450,
        )
        db.add(run)
        db.commit()
        db.refresh(run)

        assert run.id is not None
        assert run.run_id == "run-abc-123"
        assert run.node_name == "planner"
        assert run.duration_ms == 450
        assert run.created_at is not None
    finally:
        db.close()


def test_profile_defaults():
    """Verify JSON columns default to empty containers."""
    _reset()
    db = SessionLocal()
    try:
        profile = Profile(name="Minimal User")
        db.add(profile)
        db.commit()
        db.refresh(profile)

        assert profile.resume_json == {}
        assert profile.experience_json == []
        assert profile.education_json == []
        assert profile.skills == []
        assert profile.certifications_json == []
        assert profile.preferences_json == {}
        assert profile.created_at is not None
        assert profile.updated_at is not None
    finally:
        db.close()
