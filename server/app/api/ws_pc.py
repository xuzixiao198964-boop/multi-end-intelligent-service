"""
WebSocket for PC agent: connect with ?device_id=xxx&token=yyy. 带 token 时建立用户与 PC 一对一绑定。
"""
import json
import logging
from fastapi import APIRouter, WebSocket, WebSocketDisconnect, Query

from app.api.devices import _devices, _device_id_from_code
from app.core.task_store import get as store_get, update as store_update
from app.core.security import decode_access_token
from app.core.user_store import user_get_by_id, binding_set
from app.services.pc_connections import register, unregister

logger = logging.getLogger(__name__)

router = APIRouter()


@router.websocket("/ws/pc-agent")
async def ws_pc_agent(
    websocket: WebSocket,
    device_id: str = Query(..., alias="device_id"),
    token: str = Query(None, alias="token"),
):
    await websocket.accept()
    # Resolve device_id
    if device_id not in _devices:
        for did, d in _devices.items():
            if d.get("device_code") == device_id:
                device_id = did
                break
        else:
            device_code_param = device_id
            device_id = _device_id_from_code(device_code_param)
            _devices[device_id] = {"device_code": device_code_param, "name": "PC", "online": False}
            logger.info("Auto-created device from WebSocket: device_id=%s device_code=%s", device_id, device_code_param)
    if token:
        user_id = decode_access_token(token)
        if user_id and user_get_by_id(user_id):
            binding_set(user_id, device_id)
            logger.info("User %s bound to device %s", user_id, device_id)
    register(device_id, websocket)
    _devices[device_id]["online"] = True
    try:
        while True:
            raw = await websocket.receive_text()
            try:
                data = json.loads(raw)
            except json.JSONDecodeError:
                continue
            msg_type = data.get("type")
            request_id = data.get("request_id")
            if msg_type == "result":
                # PC reports task result
                success = data.get("success", False)
                result = data.get("result") or {}
                debug_summary = data.get("debug_summary")
                error = data.get("error")
                if request_id:
                    if success:
                        store_update(request_id, status="done", result=result, message=None, progress=None)
                    else:
                        store_update(
                            request_id,
                            status="failed",
                            message=error or "PC 执行失败",
                            debug_summary=debug_summary,
                            progress=None,
                        )
            elif msg_type == "debug_result":
                # PC reports debug (wireshark / vlc / console)
                debug_summary = data.get("debug_summary") or {}
                if request_id:
                    rec = store_get(request_id)
                    if rec:
                        existing = rec.debug_summary or {}
                        existing.update(debug_summary)
                        store_update(request_id, debug_summary=existing)
    except WebSocketDisconnect:
        pass
    finally:
        unregister(device_id)
        _devices[device_id]["online"] = False
