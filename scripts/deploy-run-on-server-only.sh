#!/bin/bash
# 仅在服务器上执行安装/构建/启动（代码需已上传到 /root/meis-deploy）。提示输入一次 SSH 密码。
set -e
cd "$(dirname "$0")/.."
SERVER_HOST="104.244.90.202"
SERVER_USER="root"
REMOTE_DIR="/root/meis-deploy"
echo "===> On server: install deps, build mobile-web, deploy and start"
echo "     (Enter SSH password when prompted)"
ssh -o StrictHostKeyChecking=accept-new "${SERVER_USER}@${SERVER_HOST}" "cd ${REMOTE_DIR} && chmod +x scripts/install-on-server.sh && sudo ./scripts/install-on-server.sh"
echo "===> Done. API + 手机端: http://${SERVER_HOST}:8000"
