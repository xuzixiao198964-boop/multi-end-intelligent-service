@echo off
chcp 65001 >nul
cd /d "%~dp0..\mobile-web"
if not exist "node_modules" npm install
npm run build
echo.
echo Done. Output: mobile-web\dist\
echo Deploy: run deploy-to-server.sh to upload and build on server, or copy dist to server/static.
