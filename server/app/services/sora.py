"""
Sora API for video generation. Placeholder until real API is available.
"""
import logging
from app.core.config import settings

logger = logging.getLogger(__name__)


async def generate(prompt: str) -> dict:
    """
    Placeholder. Returns { "success": bool, "video_url": str | None, "error": str | None }.
    """
    if not settings.SORA_API_KEY or not settings.SORA_BASE_URL:
        return {"success": False, "video_url": None, "error": "SORA_API_KEY or SORA_BASE_URL not configured"}
    # TODO: call Sora API when available
    logger.info("Sora generate placeholder: %s", prompt[:50])
    return {"success": False, "video_url": None, "error": "Sora API not implemented yet"}
