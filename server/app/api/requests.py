"""
Receive mobile requests, parse type, route to API or PC. 需登录或游客（扣配额）；编程任务用用户绑定 PC。
"""
from fastapi import APIRouter, HTTPException, BackgroundTasks, Depends
from pydantic import BaseModel
from typing import Optional, Literal

from app.core.task_store import (
    TaskRecord,
    generate_request_id,
    put,
    get,
)
from app.core.deps import get_current_user_id, get_guest_id
from app.core.user_store import binding_get_device, guest_quota_consume
from app.services.request_runner import run_request

router = APIRouter()


class RequestInput(BaseModel):
    text: str
    type_hint: Optional[Literal["conversation", "image", "video", "programming"]] = None
    device_id: Optional[str] = None  # 登录用户可省略，用绑定 PC


class RequestResponse(BaseModel):
    request_id: str
    status: Literal["pending", "processing", "done", "failed"]
    result: Optional[dict] = None
    debug_summary: Optional[dict] = None
    message: Optional[str] = None
    progress: Optional[str] = None


def _parse_request_type(text: str, type_hint: Optional[str]) -> str:
    if type_hint:
        return type_hint
    t = text.strip().lower()
    if any(k in t for k in ("画", "图", "生成图", "image", "picture")):
        return "image"
    if any(k in t for k in ("视频", "video", "生成视频")):
        return "video"
    if any(k in t for k in ("代码", "部署", "编程", "code", "deploy", "运行")):
        return "programming"
    return "conversation"


@router.post("", response_model=RequestResponse)
async def create_request(
    body: RequestInput,
    background_tasks: BackgroundTasks,
    user_id: Optional[str] = Depends(get_current_user_id),
    guest_id: str = Depends(get_guest_id),
):
    if not user_id:
        if not guest_quota_consume(guest_id):
            raise HTTPException(status_code=402, detail=f"游客试用次数已用完（剩余 0 次），请注册或登录后使用。")
    device_id = body.device_id
    if user_id and not device_id:
        device_id = binding_get_device(user_id)
    req_type = _parse_request_type(body.text, body.type_hint)
    if req_type == "programming" and not device_id:
        raise HTTPException(status_code=400, detail="编程/部署需要绑定 PC。请先在 PC 端使用同一账号登录完成绑定。")

    request_id = generate_request_id()
    record = TaskRecord(
        request_id=request_id,
        status="pending",
        request_type=req_type,
        device_id=device_id,
        message=body.text.strip(),
        user_id=user_id,
        guest_id=guest_id if not user_id else None,
    )
    put(record)
    background_tasks.add_task(run_request, record)
    return RequestResponse(
        request_id=request_id,
        status="pending",
        progress="已提交，处理中…",
    )


@router.get("/{request_id}", response_model=RequestResponse)
async def get_request(
    request_id: str,
    user_id: Optional[str] = Depends(get_current_user_id),
    guest_id: str = Depends(get_guest_id),
):
    record = get(request_id)
    if not record:
        raise HTTPException(status_code=404, detail="Request not found.")
    if user_id and record.user_id != user_id:
        raise HTTPException(status_code=404, detail="Request not found.")
    if not user_id and record.guest_id != guest_id:
        raise HTTPException(status_code=404, detail="Request not found.")
    return RequestResponse(
        request_id=record.request_id,
        status=record.status,
        result=record.result,
        debug_summary=record.debug_summary,
        message=record.message,
        progress=record.progress,
    )
