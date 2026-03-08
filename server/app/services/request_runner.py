"""
Background: run request by type (DeepSeek / img_web_site / Sora / PC), update task store, trigger debug on failure.
"""
import asyncio
import logging
from app.core.task_store import TaskRecord, update as store_update, get as store_get
from app.services.deepseek import chat as deepseek_chat
from app.services.img_web_site import generate_and_wait as img_generate
from app.services.sora import generate as sora_generate
from app.services.pc_connections import send_task as pc_send_task, send_debug_instruction as pc_send_debug, is_online as pc_is_online

logger = logging.getLogger(__name__)


async def run_request(record: TaskRecord) -> None:
    request_id = record.request_id
    req_type = record.request_type or "conversation"
    device_id = record.device_id

    store_update(request_id, status="processing", progress="处理中…")

    if req_type == "conversation":
        out = await deepseek_chat(record.message or "")
        if out["success"]:
            store_update(request_id, status="done", result={"content": out["content"]}, message=None, progress=None)
        else:
            store_update(request_id, status="failed", message=out.get("error") or "对话失败", progress=None)
        return

    if req_type == "image":
        out = await img_generate(record.message or "")
        if out["success"]:
            store_update(
                request_id,
                status="done",
                result={"image_urls": out["image_urls"], "task_id": out.get("task_id")},
                message=None,
                progress=None,
            )
        else:
            if device_id and pc_is_online(device_id):
                store_update(request_id, progress="调试中：抓包与日志采集…")
                await pc_send_debug(device_id, request_id, "wireshark_capture", {"reason": "image_api_failed", "error": out.get("error")})
                await asyncio.sleep(8)  # wait for PC debug_result via WebSocket
            rec = store_get(request_id)
            store_update(
                request_id,
                status="failed",
                message=out.get("error") or "图片生成失败",
                progress=None,
            )
            if rec and not rec.debug_summary:
                store_update(request_id, debug_summary={"hint": "API 调用失败，若已绑定 PC 可查看调试反馈"})
        return

    if req_type == "video":
        out = await sora_generate(record.message or "")
        if out["success"] and out.get("video_url"):
            if device_id and pc_is_online(device_id):
                store_update(request_id, progress="调试中：VLC 播放验证…")
                await pc_send_debug(device_id, request_id, "vlc_verify", {"video_url": out["video_url"]})
                await asyncio.sleep(6)
            store_update(
                request_id,
                status="done",
                result={"video_url": out["video_url"]},
                message=None,
                progress=None,
            )
        else:
            store_update(request_id, status="failed", message=out.get("error") or "视频生成未实现或失败", progress=None)
        return

    if req_type == "programming":
        if not device_id:
            store_update(request_id, status="failed", message="编程/部署需要绑定 PC 设备", progress=None)
            return
        if not pc_is_online(device_id):
            store_update(request_id, status="failed", message="设备未在线，请检查 PC 端状态", progress=None)
            return
        ok = await pc_send_task(device_id, request_id, "programming", {"prompt": record.message or ""})
        if not ok:
            store_update(request_id, status="failed", message="无法下发任务到 PC", progress=None)
            return
        store_update(request_id, progress="已下发至 PC，等待执行结果…")
        await asyncio.sleep(30)  # wait for PC to send result via WebSocket
        current = store_get(request_id)
        if current and current.status == "processing":
            store_update(request_id, status="failed", message="PC 执行超时或未返回结果", progress=None)
        return
    store_update(request_id, status="failed", message="未知需求类型", progress=None)
