#!/usr/bin/env bash
# Nightly Postgres backup to off-server storage with restic.
# Cron (as the deploy user):  15 3 * * * /srv/ariv24/app/scripts/server/backup.sh >> /srv/ariv24/app/backup.log 2>&1
# Needs /srv/ariv24/app/.backup.env with RESTIC_REPOSITORY, RESTIC_PASSWORD and the storage
# credentials (e.g. B2_ACCOUNT_ID / B2_ACCOUNT_KEY). See docs/DEPLOY.md.
set -euo pipefail

APP_DIR="${APP_DIR:-/srv/ariv24/app}"
cd "$APP_DIR"

set -a
# shellcheck disable=SC1091
source .env
source .backup.env
set +a

log() { echo "[backup $(date -u +%FT%TZ)] $*"; }

log "dumping ${POSTGRES_DB}"
docker compose exec -T db pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" --format=custom \
  | restic backup --stdin --stdin-filename "${POSTGRES_DB}.dump" --tag postgres

log "pruning old snapshots"
restic forget --tag postgres --keep-daily 7 --keep-weekly 4 --keep-monthly 6 --prune

log "done"
