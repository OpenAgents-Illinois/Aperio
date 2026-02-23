"""WebSocket endpoint for real-time session communication.

Clients connect to ``/ws/session/{session_id}`` to create or rejoin a
browsing session.  The handler tracks active connections so the Navigator
can push frames and status updates back to the frontend.
"""

from __future__ import annotations

import asyncio
import logging
import os
import threading
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from aperio.database import Application, Job, Profile, SessionLocal
from aperio.navigator.runner import NavigatorRunner
from aperio.session_manager import session_manager

_USE_DUMMY = os.environ.get("APERIO_DUMMY_LLM", "0") == "1"

logger = logging.getLogger(__name__)

router = APIRouter()

# Active WebSocket connections keyed by session_id.
_connections: dict[str, WebSocket] = {}


def get_connection(session_id: str) -> WebSocket | None:
    """Return the active WebSocket for *session_id*, or ``None``."""
    return _connections.get(session_id)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

async def _send_json(ws: WebSocket, data: dict[str, Any]) -> None:
    """Send a JSON payload, silently ignoring closed-connection errors."""
    try:
        await ws.send_json(data)
    except Exception:  # pragma: no cover – defensive
        pass


# ---------------------------------------------------------------------------
# Background session runner
# ---------------------------------------------------------------------------

def run_session(session_id: str, url: str, profile_id: int, loop) -> None:
    """Run the full pipeline + navigator in a background thread.

    Streams log/field/frame/status messages through the WebSocket
    using ``asyncio.run_coroutine_threadsafe`` to bridge from this
    synchronous thread back into the async event loop.
    """
    db = SessionLocal()
    ws = get_connection(session_id)

    def send(data: dict) -> None:
        if ws:
            asyncio.run_coroutine_threadsafe(_send_json(ws, data), loop)

    try:
        # ---- Create job record ------------------------------------------------
        job = Job(url=url)
        db.add(job)
        db.commit()
        db.refresh(job)
        send({"type": "log", "message": f"Created job #{job.id} for {url}"})

        # ---- Fetch profile ----------------------------------------------------
        profile = db.query(Profile).filter(Profile.id == profile_id).first()
        if not profile:
            send({"type": "error", "message": "Profile not found"})
            session_manager.update_status(session_id, "error")
            return

        # ---- Create application record ----------------------------------------
        application = Application(
            job_id=job.id, profile_id=profile.id, status="running",
        )
        db.add(application)
        db.commit()
        db.refresh(application)

        profile_dict = {
            "name": profile.name,
            "email": profile.email,
            "phone": profile.phone,
            "location": profile.location,
            "linkedin_url": profile.linkedin_url,
            "skills": profile.skills,
            "experience_json": profile.experience_json,
            "education_json": profile.education_json,
            "preferences_json": profile.preferences_json,
            "resume_path": profile.resume_path or "",
            "additional_info": profile.additional_info or "",
        }

        # ---- Phase 1: Agent pipeline -----------------------------------------
        send({"type": "log", "message": "Starting agent pipeline..."})
        if _USE_DUMMY:
            result = {
                "submission_package": {"resume": "I have read this input", "cover_letter": "I have read this input"},
                "confidence_scores": {},
                "resume_tailored": "I have read this input",
                "cover_letter": "I have read this input",
            }
            send({"type": "log", "message": "[DUMMY] Skipped LLM pipeline"})
        else:
            from aperio.agents.graph import run_pipeline
            result = run_pipeline(job_url=url, profile=profile_dict, run_id=session_id)

        application.status = "navigating"
        application.submission_package_json = result.get("submission_package", {})
        application.confidence_report_json = result.get("confidence_scores", {})
        application.resume_version = result.get("resume_tailored", "")
        application.cover_letter_version = result.get("cover_letter", "")
        db.commit()

        send({"type": "log", "message": "Pipeline complete. Starting browser..."})

        # ---- Phase 2: Navigator with screencast -------------------------------
        pkg = dict(application.submission_package_json or {})

        runner = NavigatorRunner(
            submission_package=pkg,
            confidence_scores=dict(application.confidence_report_json or {}),
            job_url=url,
            on_live_url=lambda u: send({"type": "live_url", "url": u}),
            on_log=lambda msg: send({"type": "log", "message": msg}),
            get_correction=lambda: session_manager.pop_correction(session_id),
        )
        nav_result = runner.run(profile=profile_dict, headless=True)

        application.status = "completed"
        application.notes = "\n".join(nav_result.get("log", []))
        db.commit()

        session_manager.update_status(session_id, "completed")
        send({"type": "status", "state": "completed"})

    except Exception as e:
        send({"type": "error", "message": str(e)})
        session_manager.update_status(session_id, "error")
    finally:
        db.close()


# ---------------------------------------------------------------------------
# WebSocket route
# ---------------------------------------------------------------------------

@router.websocket("/ws/session/{session_id}")
async def session_ws(websocket: WebSocket, session_id: str) -> None:
    await websocket.accept()

    # --- Session resolution ---------------------------------------------------
    if session_id == "new":
        sid = session_manager.create("")
        await _send_json(websocket, {
            "type": "session_created",
            "session_id": sid,
        })
    else:
        session = session_manager.get(session_id)
        if session is None:
            await _send_json(websocket, {
                "type": "error",
                "message": f"Session not found: {session_id}",
            })
            await websocket.close()
            return
        sid = session_id
        await _send_json(websocket, {
            "type": "session_reconnected",
            "session_id": sid,
        })

    # --- Track connection -----------------------------------------------------
    _connections[sid] = websocket

    # --- Message loop ---------------------------------------------------------
    try:
        while True:
            data: dict[str, Any] = await websocket.receive_json()
            msg_type = data.get("type")

            if msg_type == "start":
                url = data.get("url", "")
                profile_id = data.get("profile_id", 1)
                session_manager.update_status(sid, "running")
                await _send_json(websocket, {
                    "type": "status",
                    "state": "running",
                })
                loop = asyncio.get_event_loop()
                thread = threading.Thread(
                    target=run_session,
                    args=(sid, url, profile_id, loop),
                    daemon=True,
                )
                thread.start()

            elif msg_type == "correction":
                session_manager.push_correction(sid, data)
                await _send_json(websocket, {
                    "type": "log",
                    "message": "Correction received",
                })

            elif msg_type == "pause":
                session_manager.update_status(sid, "paused")
                await _send_json(websocket, {
                    "type": "status",
                    "state": "paused",
                })

            elif msg_type == "resume":
                session_manager.update_status(sid, "running")
                await _send_json(websocket, {
                    "type": "status",
                    "state": "running",
                })

            else:
                await _send_json(websocket, {
                    "type": "error",
                    "message": f"Unknown message type: {msg_type}",
                })

    except WebSocketDisconnect:
        logger.info("WebSocket disconnected for session %s", sid)
    finally:
        _connections.pop(sid, None)
