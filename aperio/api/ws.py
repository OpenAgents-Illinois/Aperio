"""WebSocket endpoint for real-time session communication.

Clients connect to ``/ws/session/{session_id}`` to create or rejoin a
browsing session.  The handler tracks active connections so the Navigator
(Task 5) can push frames and status updates back to the frontend.
"""

from __future__ import annotations

import logging
from typing import Any

from fastapi import APIRouter, WebSocket, WebSocketDisconnect

from aperio.session_manager import session_manager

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
                session_manager.update_status(sid, "running")
                await _send_json(websocket, {
                    "type": "status",
                    "state": "running",
                })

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
