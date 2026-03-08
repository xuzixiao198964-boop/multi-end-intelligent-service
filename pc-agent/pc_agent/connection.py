"""
WebSocket connection to server: receive tasks and debug instructions, run executor/debug_tools, send results.
"""
import asyncio
import json
import logging
import httpx
import websockets
from pc_agent.config import SERVER_URL, DEVICE_CODE, MEIS_TOKEN, MEIS_USERNAME, MEIS_PASSWORD
from pc_agent.executor import run_programming_task
from pc_agent.debug_tools import wireshark_capture_summary, vlc_playback_verify, capture_console_output

logger = logging.getLogger(__name__)

# After bind we get device_id (e.g. pc-xxxxxxxx)
_device_id: str = ""
_token: str = ""


def set_token(token: str) -> None:
    """由 UI 登录成功后设置 token，建立用户与 PC 绑定。"""
    global _token
    _token = (token or "").strip()


def _get_token() -> str:
    """从 MEIS_TOKEN 或登录接口获取 token，用于建立用户与 PC 的一对一绑定。"""
    global _token
    if _token:
        return _token
    if MEIS_TOKEN:
        _token = MEIS_TOKEN
        return _token
    if MEIS_USERNAME and MEIS_PASSWORD:
        import httpx
        try:
            r = httpx.post(
                f"{SERVER_URL}/api/v1/auth/login",
                json={"username": MEIS_USERNAME, "password": MEIS_PASSWORD},
                timeout=10.0,
            )
            if r.status_code == 200:
                data = r.json()
                _token = (data.get("access_token") or "").strip()
                if _token:
                    logger.info("Logged in as user, token obtained")
                    return _token
            else:
                logger.warning("Login returned %s: %s", r.status_code, r.text[:200])
                if r.status_code == 401:
                    forgot_url = f"{SERVER_URL.rstrip('/')}#forgot" if SERVER_URL else ""
                    if forgot_url:
                        logger.info("忘记密码？请在浏览器打开网页端通过邮箱找回: %s", forgot_url)
        except Exception as e:
            logger.warning("Login failed: %s", e)
    return ""


def _ws_url() -> str:
    base = SERVER_URL.replace("http://", "ws://").replace("https://", "wss://")
    device_id = _device_id or DEVICE_CODE
    url = f"{base}/ws/pc-agent?device_id={device_id}"
    t = _get_token()
    if t:
        url += f"&token={t}"
    return url


async def _handle_message(ws: websockets.WebSocketClientProtocol, data: dict) -> None:
    msg_type = data.get("type")
    request_id = data.get("request_id")
    if msg_type == "task":
        task_type = data.get("task_type", "")
        payload = data.get("payload") or {}
        if task_type == "programming":
            prompt = payload.get("prompt", "")
            result = run_programming_task(prompt)
            await ws.send(json.dumps({
                "type": "result",
                "request_id": request_id,
                "success": result.get("success", False),
                "result": {"output": result.get("output", ""), "error": result.get("error")},
                "debug_summary": {"console": capture_console_output()},
                "error": result.get("error"),
            }))
        else:
            await ws.send(json.dumps({
                "type": "result",
                "request_id": request_id,
                "success": False,
                "error": f"Unknown task_type: {task_type}",
            }))
    elif msg_type == "debug":
        instruction = data.get("instruction", "")
        payload = data.get("payload") or {}
        if instruction == "wireshark_capture":
            summary = wireshark_capture_summary(payload.get("target_url"), payload.get("duration_sec", 10))
            await ws.send(json.dumps({
                "type": "debug_result",
                "request_id": request_id,
                "debug_summary": {"wireshark": summary},
            }))
        elif instruction == "vlc_verify":
            video_url = payload.get("video_url", "")
            verify = vlc_playback_verify(video_url)
            await ws.send(json.dumps({
                "type": "debug_result",
                "request_id": request_id,
                "debug_summary": {"vlc_verify": verify},
            }))
        elif instruction == "console_capture":
            console = capture_console_output()
            await ws.send(json.dumps({
                "type": "debug_result",
                "request_id": request_id,
                "debug_summary": {"console": console},
            }))
        else:
            await ws.send(json.dumps({
                "type": "debug_result",
                "request_id": request_id,
                "debug_summary": {"error": f"Unknown instruction: {instruction}"},
            }))


async def connect_and_loop() -> None:
    global _device_id
    # 可选：先 bind 以获取 device_id；服务端 WebSocket 连接时也会按 device_code 创建设备
    async with httpx.AsyncClient(timeout=30.0) as client:
        try:
            r = await client.post(
                f"{SERVER_URL}/api/v1/devices/bind",
                json={"device_code": DEVICE_CODE, "name": "PC-Agent"},
            )
            if r.status_code == 200:
                data = r.json()
                _device_id = data.get("device_id", "")
                logger.info("Bound device_id=%s", _device_id)
            else:
                logger.warning("Bind returned %s: %s", r.status_code, r.text)
                _device_id = ""
        except Exception as e:
            logger.error("Bind failed: %s", e)
            return
    if _get_token():
        logger.info("Using account token for user-PC binding (one-to-one)")
    else:
        logger.info("No MEIS_TOKEN/MEIS_USERNAME: anonymous device; set them to bind with web account")

    url = _ws_url()
    while True:
        try:
            async with websockets.connect(url, ping_interval=20, ping_timeout=10) as ws:
                logger.info("WebSocket connected to %s", url)
                async for raw in ws:
                    try:
                        data = json.loads(raw)
                        await _handle_message(ws, data)
                    except json.JSONDecodeError:
                        continue
                    except Exception as e:
                        logger.exception("Handle message: %s", e)
        except Exception as e:
            logger.warning("WebSocket disconnected: %s", e)
        await asyncio.sleep(5)
