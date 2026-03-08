#!/bin/bash
set -e
cd "$(dirname "$0")/../mobile-web"
[ -d node_modules ] || npm install
npm run build
echo ""
echo "Done. Output: mobile-web/dist/"
echo "Deploy: run scripts/deploy-to-server.sh to upload and build on server."
