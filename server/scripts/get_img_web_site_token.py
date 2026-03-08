#!/usr/bin/env python3
"""
从 img_web_site 登录接口获取 access_token，用于填入 meis 的 IMG_WEB_SITE_TOKEN。

用法（在 server 目录下）：
  python scripts/get_img_web_site_token.py

要求：.env 或环境变量中已设置
  IMG_WEB_SITE_BASE_URL  例如 http://localhost:8000 或 http://104.244.90.202:8000
  IMG_WEB_SITE_USERNAME  img_web_site 的用户名
  IMG_WEB_SITE_PASSWORD  对应用户的密码

成功后会打印 access_token，复制到 .env 的 IMG_WEB_SITE_TOKEN 即可。
img_web_site 的 token 默认 24 小时有效，过期后需重新获取。
"""
import os
import sys
from pathlib import Path

# 从 server 目录加载 .env
_server_dir = Path(__file__).resolve().parent.parent
_env = _server_dir / ".env"
if _env.is_file():
    from dotenv import load_dotenv
    load_dotenv(_env)

try:
    import httpx
except ImportError:
    print("请先安装: pip install httpx", file=sys.stderr)
    sys.exit(1)

BASE = (os.getenv("IMG_WEB_SITE_BASE_URL") or "").rstrip("/")
USER = os.getenv("IMG_WEB_SITE_USERNAME", "").strip()
PASS = os.getenv("IMG_WEB_SITE_PASSWORD", "")

def main():
    if not BASE:
        print("未设置 IMG_WEB_SITE_BASE_URL，请在 .env 或环境变量中配置。", file=sys.stderr)
        print("\n获取 token 的 curl 示例（请替换用户名、密码和 BASE_URL）：", file=sys.stderr)
        print('  curl -s -X POST "${IMG_WEB_SITE_BASE_URL}/api/v1/auth/login" \\', file=sys.stderr)
        print('    -H "Content-Type: application/json" \\', file=sys.stderr)
        print('    -d \'{"username":"你的用户名","password":"你的密码"}\'', file=sys.stderr)
        print("  响应中的 access_token 即为 IMG_WEB_SITE_TOKEN。", file=sys.stderr)
        sys.exit(1)
    if not USER or not PASS:
        print("未设置 IMG_WEB_SITE_USERNAME 或 IMG_WEB_SITE_PASSWORD。", file=sys.stderr)
        print("在 server/.env 中添加后重新运行本脚本，或使用 curl 手动调用：", file=sys.stderr)
        print(f"  curl -s -X POST \"{BASE}/api/v1/auth/login\" \\", file=sys.stderr)
        print('    -H "Content-Type: application/json" \\', file=sys.stderr)
        print('    -d \'{"username":"你的用户名","password":"你的密码"}\'', file=sys.stderr)
        sys.exit(1)

    url = f"{BASE}/api/v1/auth/login"
    try:
        r = httpx.post(url, json={"username": USER, "password": PASS}, timeout=10.0)
        r.raise_for_status()
        data = r.json()
        token = data.get("access_token")
        if not token:
            print("登录响应中无 access_token:", data, file=sys.stderr)
            sys.exit(1)
        print(token)
        print("\n请将上面一行复制到 server/.env 的 IMG_WEB_SITE_TOKEN= 后面。", file=sys.stderr)
    except httpx.HTTPStatusError as e:
        body = e.response.text[:500] if e.response else ""
        print(f"登录失败 HTTP {e.response.status_code}: {body}", file=sys.stderr)
        sys.exit(1)
    except Exception as e:
        print(f"请求失败: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
