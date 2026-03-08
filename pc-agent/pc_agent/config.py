import os
import sys
from pathlib import Path

from dotenv import load_dotenv

# 打包成 exe 时从 exe 所在目录读 .env
if getattr(sys, "frozen", False):
    _base = Path(sys.executable).resolve().parent
else:
    _base = Path(__file__).resolve().parents[1]
load_dotenv(_base / ".env")

SERVER_URL = os.getenv("SERVER_URL", "http://localhost:8001").rstrip("/")
DEVICE_CODE = os.getenv("DEVICE_CODE", "my-pc-001")
# 与网页端同一账号登录后建立一对一绑定
MEIS_TOKEN = (os.getenv("MEIS_TOKEN") or "").strip()
MEIS_USERNAME = (os.getenv("MEIS_USERNAME") or "").strip()
MEIS_PASSWORD = (os.getenv("MEIS_PASSWORD") or "").strip()
