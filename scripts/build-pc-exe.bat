@echo off
chcp 65001 >nul
cd /d "%~dp0..\pc-agent"
call build-exe.bat
