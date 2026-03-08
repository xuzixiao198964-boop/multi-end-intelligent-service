#!/bin/bash
# 在服务器上执行：安装依赖、构建手机端、部署服务端并启动。需在项目根目录执行。
# 用法：上传代码后 ssh 执行：cd /root/meis-deploy && chmod +x scripts/install-on-server.sh && sudo ./scripts/install-on-server.sh

set -e
export DEBIAN_FRONTEND=noninteractive

REPO_ROOT="$(cd "$(dirname "$0")/.." && pwd)"
SERVER_DIR="$REPO_ROOT/server"
MOBILE_DIR="$REPO_ROOT/mobile-web"
APP_USER=meis
APP_DIR=/opt/meis

if [ ! -f "$SERVER_DIR/app/main.py" ]; then
  echo "Error: server/app/main.py not found. Upload full project and run from repo root."
  exit 1
fi

echo "===> Install system packages (Python + Node)"
apt-get update -qq
apt-get install -y -qq python3.12 python3.12-venv python3-pip curl
# Node 18
if ! command -v node &>/dev/null; then
  curl -fsSL https://deb.nodesource.com/setup_18.x | bash -
  apt-get install -y -qq nodejs
fi
node -v
npm -v

echo "===> Create app user and dir"
if ! id "$APP_USER" &>/dev/null; then
  useradd -r -s /bin/bash -d "$APP_DIR" -m "$APP_USER"
fi
mkdir -p "$APP_DIR"
# 先备份 .env（若存在），再删掉旧 server 后整份覆盖，避免 cp 未覆盖导致旧代码残留
if [ -f "$APP_DIR/server/.env" ]; then
  cp -a "$APP_DIR/server/.env" "$APP_DIR/.env.bak"
fi
rm -rf "$APP_DIR/server"
cp -r "$SERVER_DIR" "$APP_DIR/server"
SRV_DIR="$APP_DIR/server"
if [ -f "$APP_DIR/.env.bak" ]; then
  mv "$APP_DIR/.env.bak" "$SRV_DIR/.env"
fi

echo "===> Build mobile-web (npm install + npm run build)"
if [ -f "$MOBILE_DIR/package.json" ]; then
  cd "$MOBILE_DIR"
  npm install --silent
  npm run build
  mkdir -p "$SRV_DIR/static"
  cp -r dist/* "$SRV_DIR/static/"
  chown -R "$APP_USER:$APP_USER" "$SRV_DIR"
  cd "$REPO_ROOT"
else
  echo "Warning: mobile-web not found, skip frontend build. Create server/static manually if needed."
fi

echo "===> Python venv and deps"
cd "$SRV_DIR"
python3.12 -m venv .venv
"$SRV_DIR/.venv/bin/pip" install -q --upgrade pip
"$SRV_DIR/.venv/bin/pip" install -q -r requirements.txt
[ -f "$SRV_DIR/.env" ] || cp "$SRV_DIR/.env.example" "$SRV_DIR/.env"
chown -R "$APP_USER:$APP_USER" "$APP_DIR"

echo "===> Systemd service"
# 使用绝对路径，避免 203/EXEC（Exec 格式错误）
MEIS_APP_DIR="/opt/meis/server"
cat > /etc/systemd/system/meis-server.service << SVC
[Unit]
Description=Multi-End Intelligent Service (API + Web)
After=network.target

[Service]
Type=simple
User=meis
Group=meis
WorkingDirectory=$MEIS_APP_DIR
Environment=PATH=$MEIS_APP_DIR/.venv/bin
ExecStart=$MEIS_APP_DIR/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8001
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
SVC
systemctl daemon-reload
systemctl enable meis-server
systemctl restart meis-server
systemctl status meis-server --no-pager || true

echo "===> Firewall (allow 8001)"
if command -v ufw &>/dev/null; then
  ufw allow 8001/tcp 2>/dev/null || true
fi

echo "===> Done. API + 手机端: http://$(hostname -I | awk '{print $1}'):8001"
echo "Edit: $SRV_DIR/.env  then: sudo systemctl restart meis-server"
