"""Password hashing and JWT for auth."""
from datetime import datetime, timezone, timedelta
from passlib.context import CryptContext
from app.core.config import settings

pwd_context = CryptContext(schemes=["bcrypt"], deprecated="auto")

# bcrypt 只接受最多 72 字节，超出会报错；统一截断到 72 字节再哈希/校验
BCRYPT_MAX_BYTES = 72


def _truncate_for_bcrypt(plain: str) -> str:
    b = plain.encode("utf-8")
    if len(b) <= BCRYPT_MAX_BYTES:
        return plain
    return b[:BCRYPT_MAX_BYTES].decode("utf-8", errors="ignore")


def hash_password(plain: str) -> str:
    return pwd_context.hash(_truncate_for_bcrypt(plain))


def verify_password(plain: str, hashed: str) -> bool:
    return pwd_context.verify(_truncate_for_bcrypt(plain), hashed)


def create_access_token(user_id: str) -> str:
    import jwt
    expire = datetime.now(timezone.utc) + timedelta(days=settings.JWT_EXPIRE_DAYS)
    out = jwt.encode(
        {"sub": user_id, "exp": expire},
        settings.SECRET_KEY,
        algorithm="HS256",
    )
    return out if isinstance(out, str) else out.decode("utf-8")


def decode_access_token(token: str) -> str | None:
    try:
        import jwt
        payload = jwt.decode(token, settings.SECRET_KEY, algorithms=["HS256"])
        return payload.get("sub")
    except Exception:
        return None
