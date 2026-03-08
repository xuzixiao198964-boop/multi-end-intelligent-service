"""User register, login, email verify, me."""
from fastapi import APIRouter, HTTPException, Request, Response, Depends
from pydantic import BaseModel
from typing import Optional

from app.core.config import settings
from app.core.security import hash_password, verify_password, create_access_token
from app.core.user_store import (
    user_create,
    user_get_by_email,
    user_get_by_username,
    user_verify_email,
    user_request_password_reset,
    user_reset_password_by_token,
)
from app.core.deps import get_current_user_id

router = APIRouter(prefix="/auth", tags=["auth"])


class RegisterBody(BaseModel):
    email: str
    password: str
    password_confirm: str = ""
    username: Optional[str] = None


class LoginBody(BaseModel):
    username: str  # 邮箱或用户名
    password: str


class UserMe(BaseModel):
    user_id: str
    email: str
    username: str
    email_verified: bool


def _validate_password(pwd: str) -> str | None:
    """密码 6～32 位，需包含大写、小写、数字、特殊字符。返回 None 表示通过，否则返回中文错误说明。"""
    if len(pwd) < 6:
        return "密码至少 6 位"
    if len(pwd) > 32:
        return "密码不超过 32 位"
    if not any(c.isupper() for c in pwd):
        return "密码需包含大写字母"
    if not any(c.islower() for c in pwd):
        return "密码需包含小写字母"
    if not any(c.isdigit() for c in pwd):
        return "密码需包含数字"
    if pwd.isalnum():
        return "密码需包含特殊字符（如 !@#$% 等）"
    return None


@router.post("/register")
async def register(body: RegisterBody, request: Request):
    if not body.email.strip():
        raise HTTPException(status_code=400, detail="请输入邮箱")
    if body.password != body.password_confirm:
        raise HTTPException(status_code=400, detail="两次输入的密码不一致")
    pwd_err = _validate_password(body.password)
    if pwd_err:
        raise HTTPException(status_code=400, detail=pwd_err)
    # bcrypt 最多 72 字节，注册前显式截断，避免 passlib 报错
    pwd_bytes = body.password.encode("utf-8")
    if len(pwd_bytes) > 72:
        pwd_bytes = pwd_bytes[:72]
    pwd_for_hash = pwd_bytes.decode("utf-8", errors="ignore")
    try:
        user = user_create(body.email, hash_password(pwd_for_hash), body.username)
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))
    if user.email_verified:
        token = create_access_token(user.user_id)
        return {
            "message": "注册成功",
            "access_token": token,
            "user": UserMe(user_id=user.user_id, email=user.email, username=user.username, email_verified=True),
        }
    verify_url = ""
    if settings.VERIFY_EMAIL_BASE_URL:
        verify_url = f"{settings.VERIFY_EMAIL_BASE_URL.rstrip('/')}/?verify={user.email_verify_token}"
    return {
        "message": "注册成功，请查收邮件验证后登录。若未配置邮件，请使用下方链接验证（开发环境）。",
        "email_verification_required": True,
        "verify_url": verify_url,
        "verify_token": user.email_verify_token if not settings.SMTP_HOST else None,
    }


@router.post("/login")
async def login(body: LoginBody, response: Response):
    if not body.username.strip():
        raise HTTPException(status_code=400, detail="请输入用户名或邮箱")
    user = user_get_by_email(body.username) or user_get_by_username(body.username)
    if not user or not verify_password(body.password, user.password_hash):
        raise HTTPException(status_code=401, detail="用户名或密码错误")
    if settings.REQUIRE_EMAIL_VERIFICATION and not user.email_verified:
        raise HTTPException(status_code=403, detail="请先完成邮箱验证后再登录")
    token = create_access_token(user.user_id)
    return {
        "access_token": token,
        "user": UserMe(user_id=user.user_id, email=user.email, username=user.username, email_verified=user.email_verified),
    }


@router.get("/verify-email")
async def verify_email(verify: str):
    user = user_verify_email(verify)
    if not user:
        raise HTTPException(status_code=400, detail="验证链接无效或已过期")
    token = create_access_token(user.user_id)
    return {
        "message": "邮箱已验证",
        "access_token": token,
        "user": UserMe(user_id=user.user_id, email=user.email, username=user.username, email_verified=True),
    }


@router.get("/me", response_model=UserMe)
async def me(user_id: Optional[str] = Depends(get_current_user_id)):
    if not user_id:
        raise HTTPException(status_code=401, detail="未登录")
    from app.core.user_store import user_get_by_id
    user = user_get_by_id(user_id)
    if not user:
        raise HTTPException(status_code=401, detail="用户不存在")
    return UserMe(user_id=user.user_id, email=user.email, username=user.username, email_verified=user.email_verified)


@router.get("/guest-quota")
async def guest_quota(request: Request):
    from app.core.deps import get_guest_id
    from app.core.user_store import guest_quota_get
    gid = get_guest_id(request)
    return {"guest_id": gid, "remaining": guest_quota_get(gid)}


class ForgotPasswordBody(BaseModel):
    email: str


class ResetPasswordBody(BaseModel):
    token: str
    new_password: str


@router.post("/forgot-password")
async def forgot_password(body: ForgotPasswordBody, request: Request):
    """提交邮箱，若存在则生成重置链接。为防枚举，无论是否存在均返回相同提示。"""
    if not body.email.strip():
        raise HTTPException(status_code=400, detail="请输入邮箱")
    user, token = user_request_password_reset(body.email.strip().lower())
    reset_url = ""
    if settings.VERIFY_EMAIL_BASE_URL and token:
        reset_url = f"{settings.VERIFY_EMAIL_BASE_URL.rstrip('/')}/?reset={token}"
    return {
        "message": "若该邮箱已注册，将收到重置链接；也可使用下方链接重置（1 小时内有效）。",
        "reset_url": reset_url if token else "",
        "reset_token": token if token and not settings.SMTP_HOST else None,
    }


@router.post("/reset-password")
async def reset_password(body: ResetPasswordBody):
    """凭邮件中的 token 设置新密码。"""
    if not body.token.strip():
        raise HTTPException(status_code=400, detail="重置链接无效")
    pwd_err = _validate_password(body.new_password)
    if pwd_err:
        raise HTTPException(status_code=400, detail=pwd_err)
    pwd_for_hash = body.new_password.encode("utf-8")[:72].decode("utf-8", errors="ignore")
    user = user_reset_password_by_token(body.token.strip(), hash_password(pwd_for_hash))
    if not user:
        raise HTTPException(status_code=400, detail="重置链接无效或已过期")
    return {"message": "密码已重置，请使用新密码登录"}
