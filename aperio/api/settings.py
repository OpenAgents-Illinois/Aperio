"""Settings endpoint — lets the frontend push runtime config to the backend."""

from fastapi import APIRouter
from pydantic import BaseModel

from aperio.config import settings

router = APIRouter(prefix="/settings", tags=["settings"])


class SettingsUpdate(BaseModel):
    openai_api_key: str | None = None
    confidence_threshold_warn: float | None = None
    confidence_threshold_block: float | None = None


@router.post("")
def update_settings(body: SettingsUpdate) -> dict:
    """Update runtime settings. Changes apply immediately without restart."""
    if body.openai_api_key is not None:
        settings.openai_api_key = body.openai_api_key
    if body.confidence_threshold_warn is not None:
        settings.confidence_threshold_warn = body.confidence_threshold_warn
    if body.confidence_threshold_block is not None:
        settings.confidence_threshold_block = body.confidence_threshold_block
    return {"ok": True}


@router.get("")
def get_settings() -> dict:
    """Return current settings (API key masked)."""
    return {
        "openai_api_key_set": bool(settings.openai_api_key),
        "confidence_threshold_warn": settings.confidence_threshold_warn,
        "confidence_threshold_block": settings.confidence_threshold_block,
    }
