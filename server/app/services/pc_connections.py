"""
PC agent WebSocket connections: device_id -> WebSocket.
Used to push tasks and debug instructions to PC, receive results.
"""
import json
import logging
from typing import Optional
from fastapi import WebSocket

logger = logging.getLogger(__name__)

# device_id -> WebSocket
_connections: dict[str, WebSocket] = {}


def register(device_id: str, ws: WebSocket) -> None:
    if device_id in _connections:
        try:
            _connections[device_id].close()
        except Exception:
            pass
    _connections[device_id] = ws
    logger.info("PC connected: device_id=%s", device_id)


def unregister(device_id: str) -> None:
    _connections.pop(device_id, None)
    logger.info("PC disconnected: device_id=%s", device_id)


def get(device_id: str) -> Optional[WebSocket]:
    return _connections.get(device_id)


def is_online(device_id: str) -> bool:
    return device_id in _connections


async def send_task(device_id: str, request_id: str, task_type: str, payload: dict) -> bool:
    """Send task to PC. Returns True if sent."""
    ws = _connections.get(device_id)
    if not ws:
        return False
    try:
        await ws.send_json({
            "type": "task",
            "request_id": request_id,
            "task_type": task_type,
            "payload": payload,
        })
        return True
    except Exception as e:
        logger.warning("Send task to %s failed: %s", device_id, e)
        return False


async def send_debug_instruction(device_id: str, request_id: str, instruction: str, payload: dict) -> bool:
    """e.g. instruction: wireshark_capture | vlc_verify | console_capture."""
    ws = _connections.get(device_id)
    if not ws:
        return False
    try:
        await ws.send_json({
            "type": "debug",
            "request_id": request_id,
            "instruction": instruction,
            "payload": payload,
        })
        return True
    except Exception as e:
        logger.warning("Send debug to %s failed: %s", device_id, e)
        return False
