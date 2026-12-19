#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
APP_DIR="$ROOT_DIR/insta-p8"
ENV_FILE="$APP_DIR/.env.local"

REQUIRED_KEYS=(
  "NEXT_PUBLIC_SUPABASE_URL"
  "NEXT_PUBLIC_SUPABASE_ANON_KEY"
  "SUPABASE_SERVICE_ROLE_KEY"
  "NEXT_PUBLIC_INSTAGRAM_APP_ID"
  "INSTAGRAM_APP_ID"
  "INSTAGRAM_APP_SECRET"
  "NEXT_PUBLIC_INSTAGRAM_REDIRECT_URI"
  "INSTAGRAM_WEBHOOK_VERIFY_TOKEN"
)

check_env() {
  if [[ ! -f "$ENV_FILE" ]]; then
    echo "Missing $ENV_FILE. Copy insta-p8/.env.example to insta-p8/.env.local first."
    return 1
  fi

  local missing=()
  for key in "${REQUIRED_KEYS[@]}"; do
    local val
    val="$(grep -E "^${key}=" "$ENV_FILE" | head -n1 | cut -d'=' -f2- | tr -d '[:space:]' || true)"
    if [[ -z "$val" ]]; then
      missing+=("$key")
    fi
  done

  if [[ ${#missing[@]} -gt 0 ]]; then
    echo "insta-p8/.env.local is missing values for: ${missing[*]}"
    return 1
  fi

  echo "All required insta-p8/.env.local keys are set."
}

cmd="${1:-check}"
export NEXT_TURBOPACK_EXPERIMENTAL_USE_SYSTEM_TLS_CERTS=1

case "$cmd" in
  check)
    echo "Node: $(node -v)"
    echo "App dir: $APP_DIR"
    check_env || true
    ;;
  build)
    cd "$APP_DIR"
    npm run build
    ;;
  dev)
    check_env
    cd "$APP_DIR"
    npm run dev
    ;;
  start)
    check_env
    cd "$APP_DIR"
    npm run start
    ;;
  *)
    echo "Usage: $0 {check|build|dev|start}"
    exit 1
    ;;
esac
