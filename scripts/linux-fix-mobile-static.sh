#!/bin/bash
# 在服务器上执行：仅构建 mobile-web 并复制到 /opt/meis/server/static，然后重启服务。
# 用法：sudo bash /root/meis-deploy/scripts/linux-fix-mobile-static.sh
# 前提：/root/meis-deploy 下已有 server、mobile-web、scripts。

set -e
REPO_ROOT="/root/meis-deploy"
MOBILE_DIR="$REPO_ROOT/mobile-web"
SRV_DIR="/opt/meis/server"
APP_USER="meis"

if [ ! -f "$MOBILE_DIR/package.json" ]; then
  echo "Error: $MOBILE_DIR/package.json not found. Upload mobile-web first."
  exit 1
fi

echo "===> Build mobile-web"
cd "$MOBILE_DIR"
npm install --silent
npm run build

echo "===> Copy dist to server/static"
mkdir -p "$SRV_DIR/static"
cp -r dist/* "$SRV_DIR/static"
chown -R "$APP_USER:$APP_USER" "$SRV_DIR/static"

echo "===> Restart meis-server"
systemctl restart meis-server
echo "===> Done. Root URL should serve mobile web now: http://$(hostname -I | awk '{print $1}'):8001"
