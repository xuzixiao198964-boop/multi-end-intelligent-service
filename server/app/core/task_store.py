"""
In-memory task store: request_id -> { status, result, debug_summary, message, ... }.
Production: use Redis or DB.
"""
import uuid
from typing import Optional
from dataclasses import dataclass


@dataclass
class TaskRecord:
    request_id: str
    status: str  # pending | processing | done | failed
    result: Optional[dict] = None
    debug_summary: Optional[dict] = None
    message: Optional[str] = None
    request_type: Optional[str] = None
    device_id: Optional[str] = None
    progress: Optional[str] = None  # e.g. "generating...", "debugging: capture"
    user_id: Optional[str] = None
    guest_id: Optional[str] = None


_store: dict[str, TaskRecord] = {}


def generate_request_id() -> str:
    return f"req-{uuid.uuid4().hex[:12]}"


def put(record: TaskRecord) -> None:
    _store[record.request_id] = record


def get(request_id: str) -> Optional[TaskRecord]:
    return _store.get(request_id)


def update(
    request_id: str,
    *,
    status: Optional[str] = None,
    result: Optional[dict] = None,
    debug_summary: Optional[dict] = None,
    message: Optional[str] = None,
    progress: Optional[str] = None,
) -> None:
    r = _store.get(request_id)
    if not r:
        return
    if status is not None:
        r.status = status
    if result is not None:
        r.result = result
    if debug_summary is not None:
        r.debug_summary = debug_summary
    if message is not None:
        r.message = message
    if progress is not None:
        r.progress = progress


