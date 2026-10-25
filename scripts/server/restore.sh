#!/usr/bin/env bash
# Restore a Postgres dump from restic into the running db container.
# Usage: scripts/server/restore.sh [snapshot-id]   (default: latest)
# WARNING: replaces the current database contents.
set -euo pipefail

APP_DIR="${APP_DIR:-/srv/ariv24/app}"
SNAPSHOT="${1:-latest}"
cd "$APP_DIR"

set -a
# shellcheck disable=SC1091
source .env
source .backup.env
set +a

read -r -p "Restore snapshot '${SNAPSHOT}' into database '${POSTGRES_DB}'? This overwrites it. [y/N] " ok
[[ "$ok" == "y" ]] || { echo "aborted"; exit 1; }

restic dump --tag postgres "$SNAPSHOT" "/${POSTGRES_DB}.dump" \
  | docker compose exec -T db pg_restore -U "$POSTGRES_USER" -d "$POSTGRES_DB" --clean --if-exists --no-owner

echo "restored ${SNAPSHOT}"
