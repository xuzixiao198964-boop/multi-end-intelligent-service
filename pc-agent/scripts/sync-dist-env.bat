@echo off
REM Sync .env to dist (run after editing .env in project root, or to refresh dist)
cd /d "%~dp0.."
if exist ".env" (
    copy /Y ".env" "dist\.env" >nul
    echo dist\.env updated from .env
) else (
    copy /Y ".env.example" "dist\.env" >nul
    echo dist\.env updated from .env.example
)
