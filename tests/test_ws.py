"""Tests for WebSocket endpoint -- session lifecycle and message handling."""

import time
from unittest.mock import MagicMock, patch

from fastapi.testclient import TestClient

from aperio.database import Base, Profile, SessionLocal, engine
from aperio.main import app
from aperio.session_manager import SessionManager

client = TestClient(app)


def _fresh_manager():
    """Return a fresh SessionManager to avoid cross-test pollution."""
    return SessionManager()


# ---------------------------------------------------------------------------
# Connection: /ws/session/new
# ---------------------------------------------------------------------------
def test_ws_connect_new_session_returns_session_created():
    """Connecting with session_id='new' should create a session and send
    a session_created message with the new session_id."""
    with client.websocket_connect("/ws/session/new") as ws:
        msg = ws.receive_json()
        assert msg["type"] == "session_created"
        assert "session_id" in msg
        # UUID4 format
        sid = msg["session_id"]
        assert len(sid) == 36
        assert sid.count("-") == 4


# ---------------------------------------------------------------------------
# Connection: /ws/session/<existing>
# ---------------------------------------------------------------------------
def test_ws_reconnect_existing_session():
    """Connecting with a known session_id should send session_reconnected."""
    # First, create a session via "new"
    with client.websocket_connect("/ws/session/new") as ws:
        msg = ws.receive_json()
        sid = msg["session_id"]

    # Now reconnect with the same session_id
    with client.websocket_connect(f"/ws/session/{sid}") as ws:
        msg = ws.receive_json()
        assert msg["type"] == "session_reconnected"
        assert msg["session_id"] == sid


def test_ws_connect_nonexistent_session_returns_error():
    """Connecting with an unknown session_id should send an error and close."""
    with client.websocket_connect("/ws/session/nonexistent-id-000") as ws:
        msg = ws.receive_json()
        assert msg["type"] == "error"
        assert "not found" in msg["message"].lower()


# ---------------------------------------------------------------------------
# Message type: unknown
# ---------------------------------------------------------------------------
def test_ws_unknown_message_type_returns_error():
    """Sending a message with an unrecognised type should return an error."""
    with client.websocket_connect("/ws/session/new") as ws:
        ws.receive_json()  # consume session_created
        ws.send_json({"type": "totally_bogus"})
        msg = ws.receive_json()
        assert msg["type"] == "error"
        assert "unknown" in msg["message"].lower()


# ---------------------------------------------------------------------------
# Message type: correction
# ---------------------------------------------------------------------------
def test_ws_correction_message_returns_log_confirmation():
    """Sending a correction should push it to the session and confirm."""
    with client.websocket_connect("/ws/session/new") as ws:
        created = ws.receive_json()
        sid = created["session_id"]

        ws.send_json({
            "type": "correction",
            "field": "email",
            "value": "new@example.com",
        })
        msg = ws.receive_json()
        assert msg["type"] == "log"
        assert "correction" in msg["message"].lower()


# ---------------------------------------------------------------------------
# Message type: start
# ---------------------------------------------------------------------------
def test_ws_start_message_returns_running_status():
    """Sending 'start' should respond with status=running."""
    with patch("aperio.api.ws.run_session"):
        with client.websocket_connect("/ws/session/new") as ws:
            ws.receive_json()  # consume session_created
            ws.send_json({"type": "start"})
            msg = ws.receive_json()
            assert msg["type"] == "status"
            assert msg["state"] == "running"


# ---------------------------------------------------------------------------
# Message type: pause / resume
# ---------------------------------------------------------------------------
def test_ws_pause_changes_status():
    """Sending 'pause' should update session status and send confirmation."""
    with client.websocket_connect("/ws/session/new") as ws:
        ws.receive_json()  # consume session_created
        ws.send_json({"type": "pause"})
        msg = ws.receive_json()
        assert msg["type"] == "status"
        assert msg["state"] == "paused"


def test_ws_resume_changes_status():
    """Sending 'resume' should update session status and send confirmation."""
    with client.websocket_connect("/ws/session/new") as ws:
        ws.receive_json()  # consume session_created
        # Pause first, then resume
        ws.send_json({"type": "pause"})
        ws.receive_json()  # consume pause status
        ws.send_json({"type": "resume"})
        msg = ws.receive_json()
        assert msg["type"] == "status"
        assert msg["state"] == "running"


# ---------------------------------------------------------------------------
# Connection tracking (get_connection helper)
# ---------------------------------------------------------------------------
def test_ws_connection_tracked_during_session():
    """While connected, get_connection should return the WebSocket;
    after disconnect it should return None."""
    from aperio.api.ws import get_connection

    with client.websocket_connect("/ws/session/new") as ws:
        created = ws.receive_json()
        sid = created["session_id"]
        # Connection should be tracked while open
        assert get_connection(sid) is not None

    # After disconnect the entry should be cleaned up
    assert get_connection(sid) is None


# ---------------------------------------------------------------------------
# Message type: start (full pipeline integration)
# ---------------------------------------------------------------------------
def test_ws_start_creates_job_and_runs_pipeline():
    """Sending start with url + profile_id should create a Job, run the
    agent pipeline in a background thread, and invoke the Navigator.

    Note: The TestClient uses a synchronous transport, so messages sent
    from the background thread via ``asyncio.run_coroutine_threadsafe``
    will not arrive at the test WebSocket.  We verify correctness through
    mock assertions and database state instead.
    """
    # Reset tables to a known state and seed a profile
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    db = SessionLocal()
    profile = Profile(name="Test User", email="test@test.com")
    db.add(profile)
    db.commit()
    pid = profile.id
    db.close()

    with patch("aperio.agents.graph.run_pipeline") as mock_pipeline, \
         patch("aperio.api.ws.NavigatorRunner") as MockNavRunner:

        mock_pipeline.return_value = {
            "submission_package": {"resume": "tailored resume"},
            "confidence_scores": {"overall": 0.9},
            "resume_tailored": "tailored resume text",
            "cover_letter": "cover letter text",
        }
        mock_nav_instance = MagicMock()
        mock_nav_instance.run.return_value = {
            "success": True,
            "log": ["Navigated", "Done"],
        }
        MockNavRunner.return_value = mock_nav_instance

        with client.websocket_connect("/ws/session/new") as ws:
            created = ws.receive_json()
            assert created["type"] == "session_created"

            ws.send_json({
                "type": "start",
                "url": "https://example.com/jobs/1",
                "profile_id": pid,
            })

            # The immediate response is status=running
            status_msg = ws.receive_json()
            assert status_msg["type"] == "status"
            assert status_msg["state"] == "running"

        # Give the background thread time to complete after WS closes
        time.sleep(1.5)

        # Verify the pipeline was called with the correct job URL
        mock_pipeline.assert_called_once()
        call_kwargs = mock_pipeline.call_args
        assert call_kwargs[1]["job_url"] == "https://example.com/jobs/1"

        # Verify NavigatorRunner was instantiated and run() was called
        MockNavRunner.assert_called_once()
        mock_nav_instance.run.assert_called_once()

        # Verify DB state: a Job and Application should exist
        db = SessionLocal()
        from aperio.database import Application, Job
        jobs = db.query(Job).all()
        assert len(jobs) >= 1
        assert jobs[-1].url == "https://example.com/jobs/1"

        apps = db.query(Application).all()
        assert len(apps) >= 1
        latest_app = apps[-1]
        assert latest_app.status == "completed"
        assert latest_app.resume_version == "tailored resume text"
        assert latest_app.cover_letter_version == "cover letter text"
        db.close()


def test_ws_start_with_missing_profile_sets_error_status():
    """If the profile_id does not exist, run_session should set status to
    error on the session manager."""
    # Reset tables -- no profile seeded
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)

    with client.websocket_connect("/ws/session/new") as ws:
        created = ws.receive_json()
        sid = created["session_id"]
        assert created["type"] == "session_created"

        ws.send_json({
            "type": "start",
            "url": "https://example.com/jobs/1",
            "profile_id": 9999,
        })

        # Immediate response is status=running
        status_msg = ws.receive_json()
        assert status_msg["type"] == "status"
        assert status_msg["state"] == "running"

    # Give the background thread time to hit the missing-profile path
    time.sleep(0.5)

    # The session status should have been set to "error" by run_session
    from aperio.session_manager import session_manager
    session = session_manager.get(sid)
    assert session is not None
    assert session.status == "error"

    # A Job record should have been created (it happens before the profile lookup)
    db = SessionLocal()
    from aperio.database import Job
    jobs = db.query(Job).all()
    assert any(j.url == "https://example.com/jobs/1" for j in jobs)
    db.close()
