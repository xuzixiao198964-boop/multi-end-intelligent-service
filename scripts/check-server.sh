#!/bin/bash
# 在服务器上执行，检查 8000 端口和 meis 服务。用法：ssh 登录后 bash check-server.sh 或直接复制下面命令执行。
echo "=== service status ==="
systemctl status meis-server --no-pager 2>/dev/null || true
echo ""
echo "=== curl localhost:8000/ping ==="
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8000/ping
echo ""
echo "=== curl localhost:8000/health ==="
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8000/health
echo ""
echo "=== curl localhost:8000/ ==="
curl -s -o /dev/null -w "%{http_code}" http://127.0.0.1:8000/
echo ""
echo "=== static dir on server ==="
ls -la /opt/meis/server/static/ 2>/dev/null || echo "no static dir"
