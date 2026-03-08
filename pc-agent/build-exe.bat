@echo off
chcp 65001 >nul
cd /d "%~dp0"
REM 默认操作：PC 端每次修改代码后运行此脚本生成可执行文件。

if not exist ".venv\Scripts\python.exe" (
    echo Creating venv...
    python -m venv .venv
)
.venv\Scripts\python.exe -m pip install -q -r requirements.txt
.venv\Scripts\python.exe -m pip install -q pyinstaller

echo [1/2] Building PC-Agent.exe ...
.venv\Scripts\python.exe -m PyInstaller --clean --noconfirm PC-Agent.spec

if errorlevel 1 ( echo Build failed. & pause & exit /b 1 )

echo [2/2] Preparing dist...
if exist ".env" (
    copy /Y ".env" "dist\.env" >nul
    echo Copied .env to dist\
) else (
    if not exist "dist\.env" (
        copy ".env.example" "dist\.env" >nul
        echo Copied .env.example to dist\.env
    )
)

echo.
echo Done. Exe: %~dp0dist\PC-Agent.exe
echo Run: dist\PC-Agent.exe  (ensure dist\.env has SERVER_URL and DEVICE_CODE)
pause
