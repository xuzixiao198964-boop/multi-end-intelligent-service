#!/bin/bash
cd "$(dirname "$0")/.."
echo "获取 img_web_site token，请确保 server/.env 中已设置："
echo "  IMG_WEB_SITE_BASE_URL、IMG_WEB_SITE_USERNAME、IMG_WEB_SITE_PASSWORD"
echo ""
if [ -x ".venv/bin/python" ]; then
    .venv/bin/python scripts/get_img_web_site_token.py
else
    python3 scripts/get_img_web_site_token.py
fi
