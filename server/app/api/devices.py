"""
Device binding: 用户与 PC 一对一。PC 端用同一账号登录即建立绑定；网页端仅查看/解绑。
"""
import hashlib
from fastapi import APIRouter, HTTPException, Depends
from pydantic import BaseModel
from typing import Optional

from app.core.user_store import binding_get_device, binding_remove_by_user
from app.core.deps import get_current_user_id, get_current_user_id_required

router = APIRouter()


class DeviceBind(BaseModel):
    device_code: str
    name: Optional[str] = None


class DeviceInfo(BaseModel):
    device_id: str
    device_code: str
    name: Optional[str]
    online: bool


# device_id -> { device_code, name, online }; 绑定关系在 user_store
_devices: dict = {}


def _device_id_from_code(device_code: str) -> str:
    h = hashlib.sha256(device_code.encode()).hexdigest()[:12]
    return f"pc-{h}"


# PC 端连接 WebSocket 时带 token，由 ws_pc 调用 binding_set；此处仅保留向后兼容的 bind（不推荐）
@router.post("/bind", response_model=DeviceInfo)
def bind_device(body: DeviceBind):
    device_id = _device_id_from_code(body.device_code)
    _devices[device_id] = {"device_code": body.device_code, "name": body.name or "PC", "online": False}
    return DeviceInfo(device_id=device_id, device_code=body.device_code, name=_devices[device_id]["name"], online=_devices[device_id].get("online", False))


@router.delete("/mine")
def unbind_my_device(user_id: str = Depends(get_current_user_id_required)):
    binding_remove_by_user(user_id)
    return {"ok": True}


@router.get("/mine", response_model=Optional[DeviceInfo])
async def get_my_device(user_id: str = Depends(get_current_user_id_required)):
    device_id = binding_get_device(user_id)
    if not device_id or device_id not in _devices:
        return None
    d = _devices[device_id]
    return DeviceInfo(device_id=device_id, device_code=d["device_code"], name=d.get("name"), online=d.get("online", False))


@router.get("", response_model=list)
async def list_devices(user_id: Optional[str] = Depends(get_current_user_id)):
    # 未登录返回空；登录后只返回当前用户绑定的那一台（一对一）
    if not user_id:
        return []
    device_id = binding_get_device(user_id)
    if not device_id or device_id not in _devices:
        return []
    d = _devices[device_id]
    return [DeviceInfo(device_id=device_id, device_code=d["device_code"], name=d.get("name"), online=d.get("online", False))]
