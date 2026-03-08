from pydantic_settings import BaseSettings
from typing import List


class Settings(BaseSettings):
    HOST: str = "0.0.0.0"
    PORT: int = 8001  # 8000 常被 img_web_site 占用，本服务用 8001
    SECRET_KEY: str = "change-me"

    DEEPSEEK_API_KEY: str = ""
    DEEPSEEK_BASE_URL: str = "https://api.deepseek.com"

    IMG_WEB_SITE_BASE_URL: str = "http://localhost:8000"
    IMG_WEB_SITE_TOKEN: str = ""

    SORA_API_KEY: str = ""
    SORA_BASE_URL: str = ""

    REDIS_URL: str = "redis://localhost:6379/0"

    API_RETRY_COUNT: int = 3
    DEBUG_RESULT_RETENTION_DAYS: int = 7

    # Auth: JWT, guest quota, email verification
    JWT_EXPIRE_DAYS: int = 30
    GUEST_QUOTA: int = 5  # 游客试用次数
    REQUIRE_EMAIL_VERIFICATION: bool = False  # True 时邮箱注册需验证后登录（需配置 SMTP 或 VERIFY_EMAIL_BASE_URL）
    SMTP_HOST: str = ""
    SMTP_PORT: int = 587
    SMTP_USER: str = ""
    SMTP_PASSWORD: str = ""
    SMTP_FROM: str = ""
    VERIFY_EMAIL_BASE_URL: str = ""  # 验证链接前缀，如 https://your-domain.com

    CORS_ORIGINS: List[str] = ["*"]

    class Config:
        env_file = ".env"
        extra = "ignore"


settings = Settings()
