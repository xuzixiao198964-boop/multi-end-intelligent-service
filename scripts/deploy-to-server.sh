#!/bin/bash
# 在 Git Bash 中运行：bash scripts/deploy-to-server.sh
# 上传 server + mobile-web + scripts，在服务器上构建并启动。会两次提示输入 SSH 密码。

set -e
cd "$(dirname "$0")/.."
SERVER_HOST="104.244.90.202"
SERVER_USER="root"
REMOTE_DIR="/root/meis-deploy"

echo "===> Upload project (server + mobile-web + scripts) to ${SERVER_USER}@${SERVER_HOST}:${REMOTE_DIR}"
echo "     (Enter SSH password when prompted)"
scp -r -o StrictHostKeyChecking=accept-new server mobile-web scripts "${SERVER_USER}@${SERVER_HOST}:${REMOTE_DIR}/"

echo "===> On server: install deps, build mobile-web, deploy and start service"
echo "     (Enter SSH password when prompted again)"
ssh -o StrictHostKeyChecking=accept-new "${SERVER_USER}@${SERVER_HOST}" "cd ${REMOTE_DIR} && chmod +x scripts/install-on-server.sh && sudo ./scripts/install-on-server.sh"

echo "===> Done. API + 手机端: http://${SERVER_HOST}:8001"
