# 默认操作：PC 端每次修改代码后运行此脚本生成可执行文件。
# Usage: cd pc-agent; .\build-exe.ps1

$ErrorActionPreference = "Stop"
$Root = $PSScriptRoot
Set-Location $Root

Write-Host "===> Install PyInstaller" -ForegroundColor Cyan
& python -m pip install -q pyinstaller

Write-Host "===> Build PC-Agent.exe (PC-Agent.spec)" -ForegroundColor Cyan
& python -m PyInstaller --clean --noconfirm PC-Agent.spec

if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "===> Prepare dist" -ForegroundColor Cyan
if (Test-Path ".env") {
    Copy-Item -Path ".env" -Destination "dist\.env" -Force
    Write-Host "Copied .env to dist\" -ForegroundColor Gray
} elseif (-not (Test-Path "dist\.env")) {
    Copy-Item -Path ".env.example" -Destination "dist\.env"
    Write-Host "Copied .env.example to dist\.env" -ForegroundColor Gray
}

Write-Host "===> Done. Exe: $Root\dist\PC-Agent.exe" -ForegroundColor Green
Write-Host "     Run: dist\PC-Agent.exe (ensure dist\.env has SERVER_URL, DEVICE_CODE)" -ForegroundColor Gray
