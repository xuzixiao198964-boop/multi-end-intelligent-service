# Deploy server to 104.244.90.202 via SSH
# Run in PowerShell from project root: .\scripts\deploy-to-server.ps1
# You will be prompted for SSH password (twice: scp + ssh).
# 上传 server + mobile-web + scripts，在服务器上构建手机端并复制到 server/static，根路径才能打开手机网页。

$ErrorActionPreference = "Stop"
$ServerHost = "104.244.90.202"
$ServerUser = "root"
$RemoteDir = "/root/meis-deploy"
$ProjectRoot = Split-Path -Parent $PSScriptRoot
$ServerDir = Join-Path $ProjectRoot "server"
$MobileDir = Join-Path $ProjectRoot "mobile-web"
$ScriptsDir = Join-Path $ProjectRoot "scripts"

if (-not (Test-Path (Join-Path $ServerDir "app\main.py"))) {
    Write-Host "Error: server/app/main.py not found. Run from multi-end-intelligent-service root." -ForegroundColor Red
    exit 1
}
if (-not (Test-Path (Join-Path $MobileDir "package.json"))) {
    Write-Host "Warning: mobile-web/package.json not found. Deploy will continue but root URL will return JSON until mobile-web is built on server." -ForegroundColor Yellow
}

Write-Host "===> Upload server + mobile-web + scripts to ${ServerUser}@${ServerHost}:${RemoteDir}" -ForegroundColor Cyan
Write-Host "     (Enter SSH password when prompted)" -ForegroundColor Gray
& scp -r -o StrictHostKeyChecking=accept-new $ServerDir $MobileDir $ScriptsDir "${ServerUser}@${ServerHost}:${RemoteDir}/"
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "===> On server: install deps, build mobile-web, deploy and start" -ForegroundColor Cyan
Write-Host "     (Enter SSH password when prompted again)" -ForegroundColor Gray
$RemoteCmd = "cd $RemoteDir && chmod +x scripts/install-on-server.sh && sudo ./scripts/install-on-server.sh"
& ssh -o StrictHostKeyChecking=accept-new "${ServerUser}@${ServerHost}" $RemoteCmd
if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }

Write-Host "===> Done. API + 手机端网页: http://${ServerHost}:8001" -ForegroundColor Green
Write-Host "     Edit .env on server: ssh ${ServerUser}@${ServerHost} 'sudo nano /opt/meis/server/.env'" -ForegroundColor Gray
