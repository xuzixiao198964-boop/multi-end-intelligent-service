@echo off
chcp 65001 >nul
cd /d "%~dp0"

if not exist ".venv\Scripts\python.exe" (
    echo [PC-Agent] Creating venv...
    python -m venv .venv
    if errorlevel 1 (
        echo [PC-Agent] ERROR: Python not found. Please install Python 3.11+ from https://www.python.org/downloads/
        echo Install path: C:\Python311 or "Add Python to PATH" checked.
        pause
        exit /b 1
    )
)
.venv\Scripts\python.exe -m pip install -q -r requirements.txt
if errorlevel 1 (
    echo [PC-Agent] pip install failed.
    pause
    exit /b 1
)
if not exist ".env" (
    copy .env.example .env
    echo [PC-Agent] Created .env - please set SERVER_URL and DEVICE_CODE, then run again.
    notepad .env
    exit /b 0
)
.venv\Scripts\python.exe -m pc_agent.main
pause
