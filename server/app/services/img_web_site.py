"""
img_web_site API: create image generation task, poll until done.
On failure return error and optionally trigger PC debug (handled by caller).
"""
import logging
import asyncio
import httpx
from app.core.config import settings

logger = logging.getLogger(__name__)


def _headers() -> dict:
    h = {"Content-Type": "application/json"}
    if settings.IMG_WEB_SITE_TOKEN:
        h["Authorization"] = f"Bearer {settings.IMG_WEB_SITE_TOKEN}"
    return h


async def create_task(prompt: str, aspect_ratio: str = "1:1", num_images: int = 1) -> dict:
    """
    POST /api/v1/tasks. Returns { "success": bool, "task_id": int | None, "error": str | None }.
    """
    base = settings.IMG_WEB_SITE_BASE_URL.rstrip("/")
    url = f"{base}/api/v1/tasks"
    body = {"prompt": prompt, "aspect_ratio": aspect_ratio, "num_images": num_images}
    try:
        async with httpx.AsyncClient(timeout=15.0) as client:
            r = await client.post(url, json=body, headers=_headers())
            if r.status_code != 200:
                err = r.text[:300]
                if r.status_code == 401 or "未登录" in err or "登录已过期" in err:
                    err = "图片服务未登录或 token 已过期，请在服务端 .env 中配置有效的 IMG_WEB_SITE_TOKEN"
                else:
                    err = f"HTTP {r.status_code}: {err}"
                return {"success": False, "task_id": None, "error": err}
            data = r.json()
            task_id = data.get("id")
            return {"success": True, "task_id": task_id, "error": None}
    except Exception as e:
        logger.exception("img_web_site create_task failed")
        return {"success": False, "task_id": None, "error": str(e)}


async def get_task_status(task_id: int) -> dict:
    """
    GET /api/v1/tasks/{id}. Returns { "status": str, "image_ids": list, "error_message": str | None }.
    """
    base = settings.IMG_WEB_SITE_BASE_URL.rstrip("/")
    url = f"{base}/api/v1/tasks/{task_id}"
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            r = await client.get(url, headers=_headers())
            if r.status_code != 200:
                return {"status": "failed", "image_ids": [], "error_message": r.text[:200]}
            data = r.json()
            return {
                "status": data.get("status", "unknown"),
                "image_ids": data.get("image_ids", []),
                "error_message": data.get("error_message"),
            }
    except Exception as e:
        return {"status": "failed", "image_ids": [], "error_message": str(e)}


async def get_image_url(image_id: int) -> str | None:
    """GET /api/v1/images/{id}, return image_url or None."""
    base = settings.IMG_WEB_SITE_BASE_URL.rstrip("/")
    url = f"{base}/api/v1/images/{image_id}"
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            r = await client.get(url, headers=_headers())
            if r.status_code != 200:
                return None
            data = r.json()
            return data.get("image_url") or data.get("url")
    except Exception:
        return None


async def generate_and_wait(prompt: str, poll_interval: float = 3.0, max_wait: float = 120.0) -> dict:
    """
    Create task, poll until completed/failed. Returns:
    { "success": bool, "image_urls": list[str], "error": str | None, "task_id": int | None }.
    """
    created = await create_task(prompt)
    if not created["success"]:
        return {"success": False, "image_urls": [], "error": created["error"], "task_id": None}
    task_id = created["task_id"]
    if not task_id:
        return {"success": False, "image_urls": [], "error": "No task_id returned", "task_id": None}

    deadline = asyncio.get_event_loop().time() + max_wait
    while asyncio.get_event_loop().time() < deadline:
        st = await get_task_status(task_id)
        status = st["status"]
        if status == "completed":
            urls = []
            for iid in st.get("image_ids", []):
                u = await get_image_url(iid)
                if u:
                    urls.append(u)
            return {"success": True, "image_urls": urls, "error": None, "task_id": task_id}
        if status in ("failed", "error"):
            return {
                "success": False,
                "image_urls": [],
                "error": st.get("error_message") or "Task failed",
                "task_id": task_id,
            }
        await asyncio.sleep(poll_interval)

    return {"success": False, "image_urls": [], "error": "Timeout waiting for task", "task_id": task_id}
