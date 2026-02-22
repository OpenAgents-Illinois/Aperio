"""Tests for WebSocket endpoint -- session lifecycle and message handling."""

from fastapi.testclient import TestClient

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
