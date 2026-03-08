#!/bin/bash
# 在 Ubuntu 24.04 服务器上安装并部署多端智能服务 - 服务端
# 用法：在服务器上进入项目 server 目录后执行：chmod +x scripts/install-on-server.sh && sudo ./scripts/install-on-server.sh

set -e
export DEBIAN_FRONTEND=noninteractive

# 当前目录应为 server（即含 app/main.py 的目录）
SRV_DIR="$(cd "$(dirname "$0")/.." && pwd)"
if [ ! -f "$SRV_DIR/app/main.py" ]; then
  echo "Error: app/main.py not found in $SRV_DIR. Run this script from server/ or server/scripts/."
  exit 1
fi

echo "===> Install system packages"
apt-get update -qq
apt-get install -y -qq python3.12 python3.12-venv python3-pip

echo "===> Create app user and dir"
APP_USER=meis
APP_DIR=/opt/meis
if ! id "$APP_USER" &>/dev/null; then
  useradd -r -s /bin/bash -d "$APP_DIR" -m "$APP_USER"
fi
mkdir -p "$APP_DIR"
cp -r "$SRV_DIR" "$APP_DIR/server"
chown -R "$APP_USER:$APP_USER" "$APP_DIR"
SRV_DIR="$APP_DIR/server"

echo "===> Python venv and deps"
cd "$SRV_DIR"
python3.12 -m venv .venv
"$SRV_DIR/.venv/bin/pip" install -q --upgrade pip
"$SRV_DIR/.venv/bin/pip" install -q -r requirements.txt
[ -f "$SRV_DIR/.env" ] || cp "$SRV_DIR/.env.example" "$SRV_DIR/.env"
chown -R "$APP_USER:$APP_USER" "$APP_DIR"

echo "===> Systemd service"
cat > /etc/systemd/system/meis-server.service << SVC
[Unit]
Description=Multi-End Intelligent Service (Server)
After=network.target

[Service]
Type=simple
User=meis
Group=meis
WorkingDirectory=$SRV_DIR
Environment=PATH=$SRV_DIR/.venv/bin
ExecStart=$SRV_DIR/.venv/bin/uvicorn app.main:app --host 0.0.0.0 --port 8000
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
SVC
systemctl daemon-reload
systemctl enable meis-server
systemctl start meis-server
systemctl status meis-server --no-pager || true

echo "===> Firewall (allow 8000)"
if command -v ufw &>/dev/null; then
  ufw allow 8000/tcp 2>/dev/null || true
  ufw status 2>/dev/null || true
fi

echo "===> Done. Server: http://$(hostname -I | awk '{print $1}'):8000"
echo "Edit config: $SRV_DIR/.env  then: sudo systemctl restart meis-server"
