"""
In-memory user store and guest quota, user-device binding (one-to-one).
Production: use DB + Redis.
"""
import secrets
from datetime import datetime, timezone, timedelta
from dataclasses import dataclass
from typing import Optional

from app.core.config import settings


@dataclass
class User:
    user_id: str
    email: str
    username: str
    password_hash: str
    email_verified: bool
    email_verify_token: Optional[str] = None
    email_verify_expires: Optional[datetime] = None
    created_at: Optional[datetime] = None
    password_reset_token: Optional[str] = None
    password_reset_expires: Optional[datetime] = None


_users: dict[str, User] = {}  # user_id -> User
_email_to_id: dict[str, str] = {}  # email lower -> user_id
_username_to_id: dict[str, str] = {}  # username lower -> user_id
_verify_tokens: dict[str, str] = {}  # token -> user_id
_reset_tokens: dict[str, str] = {}  # token -> user_id
_guest_quota: dict[str, int] = {}  # guest_id -> remaining count
# 用户与 PC 一对一绑定：一个用户只能绑一台 PC，一台 PC 只能被一个用户绑
_user_binding: dict[str, str] = {}  # user_id -> device_id
_device_binding: dict[str, str] = {}  # device_id -> user_id


def _make_user_id() -> str:
    return f"u-{secrets.token_hex(8)}"


def user_create(email: str, password_hash: str, username: Optional[str] = None) -> User:
    email_lower = email.strip().lower()
    if email_lower in _email_to_id:
        raise ValueError("该邮箱已注册")
    username = (username or email_lower).strip()
    if not username:
        username = email_lower.split("@")[0]
    uname_lower = username.lower()
    if uname_lower in _username_to_id:
        raise ValueError("该用户名已被使用")
    user_id = _make_user_id()
    need_verify = settings.REQUIRE_EMAIL_VERIFICATION
    token = secrets.token_urlsafe(32) if need_verify else None
    expires = (datetime.now(timezone.utc) + timedelta(hours=24)) if need_verify else None
    user = User(
        user_id=user_id,
        email=email_lower,
        username=username,
        password_hash=password_hash,
        email_verified=not need_verify,
        email_verify_token=token,
        email_verify_expires=expires,
        created_at=datetime.now(timezone.utc),
    )
    _users[user_id] = user
    _email_to_id[email_lower] = user_id
    _username_to_id[uname_lower] = user_id
    if token:
        _verify_tokens[token] = user_id
    return user


def user_get_by_id(user_id: str) -> Optional[User]:
    return _users.get(user_id)


def user_get_by_email(email: str) -> Optional[User]:
    uid = _email_to_id.get(email.strip().lower())
    return _users.get(uid) if uid else None


def user_get_by_username(username: str) -> Optional[User]:
    uid = _username_to_id.get(username.strip().lower())
    return _users.get(uid) if uid else None


def user_verify_email(token: str) -> Optional[User]:
    user_id = _verify_tokens.pop(token, None)
    if not user_id:
        return None
    user = _users.get(user_id)
    if not user or not user.email_verify_expires or user.email_verify_expires < datetime.now(timezone.utc):
        return None
    user.email_verified = True
    user.email_verify_token = None
    user.email_verify_expires = None
    return user


def user_request_password_reset(email: str) -> tuple[Optional[User], Optional[str]]:
    """生成重置 token，返回 (user, token) 或 (None, None)。"""
    user = user_get_by_email(email)
    if not user:
        return None, None
    token = secrets.token_urlsafe(32)
    expires = datetime.now(timezone.utc) + timedelta(hours=1)
    user.password_reset_token = token
    user.password_reset_expires = expires
    _reset_tokens[token] = user.user_id
    return user, token


def user_reset_password_by_token(token: str, new_password_hash: str) -> Optional[User]:
    user_id = _reset_tokens.pop(token, None)
    if not user_id:
        return None
    user = _users.get(user_id)
    if not user or not user.password_reset_expires or user.password_reset_expires < datetime.now(timezone.utc):
        return None
    user.password_hash = new_password_hash
    user.password_reset_token = None
    user.password_reset_expires = None
    return user


def guest_quota_get(guest_id: str) -> int:
    if guest_id not in _guest_quota:
        _guest_quota[guest_id] = settings.GUEST_QUOTA
    return _guest_quota[guest_id]


def guest_quota_consume(guest_id: str) -> bool:
    q = guest_quota_get(guest_id)
    if q <= 0:
        return False
    _guest_quota[guest_id] = q - 1
    return True


def binding_set(user_id: str, device_id: str) -> None:
    # 该用户之前绑的设备解绑
    old_d = _user_binding.pop(user_id, None)
    if old_d:
        _device_binding.pop(old_d, None)
    # 该设备之前绑的用户解绑
    old_u = _device_binding.pop(device_id, None)
    if old_u:
        _user_binding.pop(old_u, None)
    _user_binding[user_id] = device_id
    _device_binding[device_id] = user_id


def binding_get_device(user_id: str) -> Optional[str]:
    return _user_binding.get(user_id)


def binding_get_user(device_id: str) -> Optional[str]:
    return _device_binding.get(device_id)


def binding_remove_by_user(user_id: str) -> None:
    device_id = _user_binding.pop(user_id, None)
    if device_id:
        _device_binding.pop(device_id, None)


def binding_remove_by_device(device_id: str) -> None:
    user_id = _device_binding.pop(device_id, None)
    if user_id:
        _user_binding.pop(user_id, None)
