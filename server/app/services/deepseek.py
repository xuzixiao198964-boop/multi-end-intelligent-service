"""
DeepSeek API for conversation. Retry on failure.
"""
import logging
import httpx
from app.core.config import settings

logger = logging.getLogger(__name__)


async def chat(text: str) -> dict:
    """
    Call DeepSeek chat API. Returns { "success": bool, "content": str, "error": str | None }.
    """
    if not settings.DEEPSEEK_API_KEY:
        return {"success": False, "content": "", "error": "DEEPSEEK_API_KEY not configured"}

    url = f"{settings.DEEPSEEK_BASE_URL.rstrip('/')}/v1/chat/completions"
    payload = {
        "model": "deepseek-chat",
        "messages": [{"role": "user", "content": text}],
        "max_tokens": 2048,
    }
    headers = {"Authorization": f"Bearer {settings.DEEPSEEK_API_KEY}", "Content-Type": "application/json"}

    last_error = None
    for attempt in range(1, settings.API_RETRY_COUNT + 1):
        try:
            async with httpx.AsyncClient(timeout=30.0) as client:
                r = await client.post(url, json=payload, headers=headers)
                if r.status_code != 200:
                    raw = r.text[:500] or ""
                    if r.status_code == 402 or "insufficient balance" in raw.lower() or "insufficient_balance" in raw.lower():
                        last_error = "对话服务余额不足，请前往 DeepSeek 控制台充值后再试。"
                    else:
                        last_error = f"HTTP {r.status_code}: {raw[:200]}"
                    logger.warning("DeepSeek attempt %s: %s", attempt, last_error)
                    continue
                data = r.json()
                choice = data.get("choices", [{}])[0]
                content = choice.get("message", {}).get("content", "")
                return {"success": True, "content": content, "error": None}
        except Exception as e:
            last_error = str(e)
            logger.warning("DeepSeek attempt %s: %s", attempt, e)
    return {"success": False, "content": "", "error": last_error or "Unknown error"}
