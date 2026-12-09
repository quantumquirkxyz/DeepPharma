#!/usr/bin/env bash
set -Eeuo pipefail

container="deeppharma-release-backup-$$"
cleanup() { docker rm -f "$container" >/dev/null 2>&1 || true; }
trap cleanup EXIT

docker run -d --name "$container" \
  -e POSTGRES_PASSWORD=validation \
  -e POSTGRES_DB=deepharma \
  -e POSTGRES_USER=deepharma \
  -p 55432:5432 postgres:16-alpine >/dev/null

for attempt in $(seq 1 30); do
  docker exec "$container" pg_isready -U deepharma -d deepharma >/dev/null 2>&1 && break
  [[ "$attempt" -eq 30 ]] && { echo "postgres did not become ready" >&2; exit 1; }
  sleep 1
done

PGHOST=127.0.0.1 PGPORT=55432 PGUSER=deepharma PGPASSWORD=validation \
PGDATABASE=deepharma DISPOSABLE_BACKUP_TARGET=YES FORCE_POSTCHECK_FAILURE=YES \
  scripts/backup-restore-smoke.sh
