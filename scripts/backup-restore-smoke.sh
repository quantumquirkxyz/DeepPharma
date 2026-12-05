#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

: "${POSTGRES_DB:=deeppharma}"
: "${POSTGRES_USER:=deeppharma}"
: "${POSTGRES_PASSWORD:=validation-only-password}"
: "${SECRET_KEY:=validation-only-secret-key}"
export POSTGRES_DB POSTGRES_USER POSTGRES_PASSWORD SECRET_KEY
project="${COMPOSE_PROJECT_NAME:-deeppharma-smoke}"
export COMPOSE_PROJECT_NAME="$project"
backup_dir="$(mktemp -d)"
cleanup() { docker compose -p "$project" down -v --remove-orphans >/dev/null 2>&1 || true; rm -rf "$backup_dir"; }
trap cleanup EXIT

docker compose -p "$project" up -d --wait postgres
backup="$backup_dir/smoke.dump"
BACKUP_DIR="$backup_dir" ./scripts/backup-postgres.sh "$backup"
CONFIRM_RESTORE=YES ./scripts/restore-postgres.sh "$backup" deeppharma_restore
docker compose -p "$project" exec -T postgres psql -U "$POSTGRES_USER" -d deeppharma_restore -Atqc 'SELECT 1' | rg -qx '1'
printf '%s\n' 'Backup/restore smoke test passed.'
