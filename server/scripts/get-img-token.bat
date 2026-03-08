@echo off
chcp 65001 >nul
cd /d "%~dp0.."
echo 正在获取 img_web_site token，请确保本目录 .env 中已设置：
echo   IMG_WEB_SITE_BASE_URL、IMG_WEB_SITE_USERNAME、IMG_WEB_SITE_PASSWORD
echo.
if exist ".venv\Scripts\python.exe" (
    .venv\Scripts\python.exe scripts\get_img_web_site_token.py
) else (
    python scripts\get_img_web_site_token.py
)
if errorlevel 1 pause
