"""Thread-safe session manager for WebSocket browsing sessions.

Each session tracks a Navigator run: its URL, status, a FIFO correction
queue for human-in-the-loop edits, and arbitrary metadata.  The manager
is safe to call from both the async event loop and background threads.
"""

from __future__ import annotations

import threading
import uuid
from collections import deque
from dataclasses import dataclass, field
from typing import Any, Literal

SessionStatus = Literal["idle", "running", "paused", "completed", "error"]


@dataclass
class Session:
    session_id: str
    url: str
    status: SessionStatus = "idle"
    corrections: deque = field(default_factory=deque)
    metadata: dict[str, Any] = field(default_factory=dict)


class SessionManager:
    """Create, track, and tear down browsing sessions (thread-safe)."""

    def __init__(self) -> None:
        self._sessions: dict[str, Session] = {}
        self._lock = threading.Lock()

    # -- lifecycle -----------------------------------------------------------

    def create(self, url: str, *, metadata: dict[str, Any] | None = None) -> str:
        """Create a new session and return its UUID4 id."""
        sid = str(uuid.uuid4())
        session = Session(
            session_id=sid,
            url=url,
            metadata=metadata or {},
        )
        with self._lock:
            self._sessions[sid] = session
        return sid

    def get(self, session_id: str) -> Session | None:
        """Return the session or ``None`` if it does not exist."""
        with self._lock:
            return self._sessions.get(session_id)

    def remove(self, session_id: str) -> None:
        """Remove a session.  No-op if the id is unknown."""
        with self._lock:
            self._sessions.pop(session_id, None)

    def list_sessions(self) -> list[Session]:
        """Return a snapshot list of all active sessions."""
        with self._lock:
            return list(self._sessions.values())

    # -- status --------------------------------------------------------------

    def update_status(self, session_id: str, status: SessionStatus) -> None:
        """Update a session's status.  No-op if the id is unknown."""
        with self._lock:
            session = self._sessions.get(session_id)
            if session is not None:
                session.status = status

    # -- correction queue ----------------------------------------------------

    def push_correction(self, session_id: str, correction: dict) -> None:
        """Append a correction to the session's FIFO queue.  No-op if unknown."""
        with self._lock:
            session = self._sessions.get(session_id)
            if session is not None:
                session.corrections.append(correction)

    def pop_correction(self, session_id: str) -> dict | None:
        """Pop the oldest correction, or ``None`` if empty/unknown."""
        with self._lock:
            session = self._sessions.get(session_id)
            if session is not None and session.corrections:
                return session.corrections.popleft()
        return None


# Module-level singleton
session_manager = SessionManager()
