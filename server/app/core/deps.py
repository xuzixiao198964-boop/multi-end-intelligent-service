"""Auth dependencies: current user (optional), guest id."""
from fastapi import Request, Header, HTTPException, status
from typing import Optional

from app.core.security import decode_access_token
from app.core.user_store import user_get_by_id, guest_quota_get


def _token_from_request(request: Request, authorization: Optional[str] = None) -> Optional[str]:
    if authorization and authorization.startswith("Bearer "):
        return authorization[7:].strip()
    auth = request.headers.get("Authorization")
    if auth and auth.startswith("Bearer "):
        return auth[7:].strip()
    return request.cookies.get("access_token")


async def get_current_user_id(
    request: Request,
    authorization: Optional[str] = Header(None, alias="Authorization"),
) -> Optional[str]:
    token = _token_from_request(request, authorization)
    if not token:
        return None
    user_id = decode_access_token(token)
    if not user_id or not user_get_by_id(user_id):
        return None
    return user_id


async def get_current_user_id_required(
    request: Request,
    authorization: Optional[str] = Header(None, alias="Authorization"),
) -> str:
    user_id = await get_current_user_id(request, authorization)
    if not user_id:
        raise HTTPException(status_code=401, detail="未登录或登录已过期")
    return user_id


def get_guest_id(request: Request, x_guest_id: Optional[str] = Header(None, alias="X-Guest-Id")) -> str:
    gid = x_guest_id or request.cookies.get("guest_id")
    if gid:
        return gid.strip()
    import uuid
    return f"g-{uuid.uuid4().hex[:16]}"


def get_guest_quota_remaining(guest_id: str) -> int:
    return guest_quota_get(guest_id)
