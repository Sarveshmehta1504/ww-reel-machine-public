#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"
cd "$ROOT/postiz-app"
docker compose up -d postiz-postgres postiz-redis temporal temporal-elasticsearch temporal-postgresql temporal-ui
unset http_proxy https_proxy HTTP_PROXY HTTPS_PROXY all_proxy ALL_PROXY
export NODE_EXTRA_CA_CERTS=/etc/ssl/cert.pem
mkdir -p "$ROOT/logs"
nohup pnpm --filter ./apps/backend start > "$ROOT/logs/postiz-backend.log" 2>&1 &
nohup pnpm --filter ./apps/frontend start > "$ROOT/logs/postiz-frontend.log" 2>&1 &
nohup pnpm --filter ./apps/orchestrator start > "$ROOT/logs/postiz-orchestrator.log" 2>&1 &
echo "Postiz started: UI http://localhost:4200 | API http://localhost:3000"
