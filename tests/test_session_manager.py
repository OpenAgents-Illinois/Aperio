"""Tests for SessionManager — thread-safe WebSocket session lifecycle."""

import threading

from aperio.session_manager import SessionManager, session_manager


def test_create_session_returns_uuid():
    mgr = SessionManager()
    sid = mgr.create("https://example.com/apply")
    # UUID4 format: 8-4-4-4-12 hex chars
    assert len(sid) == 36
    assert sid.count("-") == 4


def test_create_session_stores_url_and_defaults():
    mgr = SessionManager()
    sid = mgr.create("https://example.com/apply")
    session = mgr.get(sid)
    assert session is not None
    assert session.url == "https://example.com/apply"
    assert session.status == "idle"
    assert len(session.corrections) == 0
    assert session.metadata == {}


def test_create_session_with_metadata():
    mgr = SessionManager()
    sid = mgr.create("https://example.com", metadata={"profile_id": 42})
    session = mgr.get(sid)
    assert session.metadata == {"profile_id": 42}


def test_get_returns_none_for_nonexistent():
    mgr = SessionManager()
    assert mgr.get("no-such-id") is None


def test_push_and_pop_correction_fifo():
    mgr = SessionManager()
    sid = mgr.create("https://example.com")
    mgr.push_correction(sid, {"field": "email", "value": "a@b.com"})
    mgr.push_correction(sid, {"field": "name", "value": "Alice"})

    first = mgr.pop_correction(sid)
    assert first == {"field": "email", "value": "a@b.com"}

    second = mgr.pop_correction(sid)
    assert second == {"field": "name", "value": "Alice"}


def test_pop_correction_empty_returns_none():
    mgr = SessionManager()
    sid = mgr.create("https://example.com")
    assert mgr.pop_correction(sid) is None


def test_pop_correction_nonexistent_session_returns_none():
    mgr = SessionManager()
    assert mgr.pop_correction("no-such-id") is None


def test_push_correction_nonexistent_session_is_noop():
    mgr = SessionManager()
    # Should not raise
    mgr.push_correction("no-such-id", {"field": "x"})


def test_update_status():
    mgr = SessionManager()
    sid = mgr.create("https://example.com")
    mgr.update_status(sid, "running")
    assert mgr.get(sid).status == "running"

    mgr.update_status(sid, "paused")
    assert mgr.get(sid).status == "paused"

    mgr.update_status(sid, "completed")
    assert mgr.get(sid).status == "completed"

    mgr.update_status(sid, "error")
    assert mgr.get(sid).status == "error"


def test_update_status_nonexistent_is_noop():
    mgr = SessionManager()
    # Should not raise
    mgr.update_status("no-such-id", "running")


def test_list_sessions():
    mgr = SessionManager()
    sid1 = mgr.create("https://a.com")
    sid2 = mgr.create("https://b.com")
    sessions = mgr.list_sessions()
    ids = [s.session_id for s in sessions]
    assert sid1 in ids
    assert sid2 in ids
    assert len(sessions) == 2


def test_list_sessions_empty():
    mgr = SessionManager()
    assert mgr.list_sessions() == []


def test_remove_session():
    mgr = SessionManager()
    sid = mgr.create("https://example.com")
    assert mgr.get(sid) is not None
    mgr.remove(sid)
    assert mgr.get(sid) is None


def test_remove_nonexistent_is_noop():
    mgr = SessionManager()
    # Should not raise
    mgr.remove("no-such-id")


def test_module_level_singleton():
    """session_manager should be a ready-to-use module-level instance."""
    assert isinstance(session_manager, SessionManager)


def test_thread_safety_concurrent_creates():
    """Multiple threads creating sessions concurrently should not corrupt state."""
    mgr = SessionManager()
    results = []
    errors = []

    def create_session(i):
        try:
            sid = mgr.create(f"https://example.com/{i}")
            results.append(sid)
        except Exception as e:
            errors.append(e)

    threads = [threading.Thread(target=create_session, args=(i,)) for i in range(50)]
    for t in threads:
        t.start()
    for t in threads:
        t.join()

    assert len(errors) == 0
    assert len(results) == 50
    assert len(set(results)) == 50  # All unique IDs
    assert len(mgr.list_sessions()) == 50
