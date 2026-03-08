@echo off
chcp 65001 >nul
cd /d "%~dp0"
title PC-Agent 一键构建

if not exist ".venv\Scripts\python.exe" (
    echo [1/4] 创建虚拟环境...
    python -m venv .venv
    if errorlevel 1 (
        echo 未检测到 Python，请先安装 Python 3.11+ 并勾选 Add to PATH.
        pause
        exit /b 1
    )
) else (
    echo [1/4] 虚拟环境已存在
)
echo [2/4] 安装依赖...
.venv\Scripts\python.exe -m pip install -q -r requirements.txt
.venv\Scripts\python.exe -m pip install -q pyinstaller
echo [3/4] 打包 exe（默认操作）...
.venv\Scripts\python.exe -m PyInstaller --clean --noconfirm PC-Agent.spec
if errorlevel 1 ( echo 打包失败. & pause & exit /b 1 )
echo [4/4] 准备 dist...
if exist ".env" (
    copy /Y ".env" "dist\.env" >nul
) else (
    if not exist "dist\.env" copy /Y ".env.example" "dist\.env" >nul
)
echo.
echo 完成. exe: %~dp0dist\PC-Agent.exe
echo 首次使用：编辑 dist\.env 设置 SERVER_URL、DEVICE_CODE，然后双击 dist\PC-Agent.exe
pause
