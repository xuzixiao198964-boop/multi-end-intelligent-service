#!/bin/bash
# 仅上传代码到服务器（不执行安装）。提示输入一次 SSH 密码。
set -e
cd "$(dirname "$0")/.."
SERVER_HOST="104.244.90.202"
SERVER_USER="root"
REMOTE_DIR="/root/meis-deploy"
echo "===> Upload server + mobile-web + scripts to ${SERVER_USER}@${SERVER_HOST}:${REMOTE_DIR}"
echo "     (Enter SSH password when prompted)"
scp -r -o StrictHostKeyChecking=accept-new server mobile-web scripts "${SERVER_USER}@${SERVER_HOST}:${REMOTE_DIR}/"
echo "===> Upload done. Run: bash scripts/deploy-run-on-server-only.sh  to build and start on server."
