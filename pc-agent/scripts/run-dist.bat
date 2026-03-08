@echo off
REM Run the built exe from dist (ensure .env in dist first)
cd /d "%~dp0..\dist"
if not exist "PC-Agent.exe" (
    echo PC-Agent.exe not found. Run build-exe.bat first.
    pause
    exit /b 1
)
if not exist ".env" (
    if exist "..\.env" (
        copy /Y "..\.env" ".env" >nul
    ) else (
        copy /Y "..\.env.example" ".env" >nul
    )
    echo Created .env - edit it to set SERVER_URL and DEVICE_CODE if needed.
)
start "" "PC-Agent.exe"
