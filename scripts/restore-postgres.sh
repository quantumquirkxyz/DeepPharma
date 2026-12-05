#!/usr/bin/env bash
set -Eeuo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
cd "$ROOT_DIR"

if [[ -f .env ]]; then
  set -a
  # shellcheck disable=SC1091
  source .env
  set +a
fi
: "${POSTGRES_USER:?POSTGRES_USER must be set in .env or the environment}"
: "${POSTGRES_PASSWORD:?POSTGRES_PASSWORD must be set in .env or the environment}"
backup="${1:?Usage: $0 path/to/backup.dump [restore_database]}"
restore_database="${2:-deeppharma_restore}"

[[ -f "$backup" ]] || { printf 'Backup not found: %s\n' "$backup" >&2; exit 2; }
[[ "$restore_database" =~ ^[a-zA-Z_][a-zA-Z0-9_]*$ ]] || {
  printf 'Restore database must be a simple PostgreSQL identifier.\n' >&2
  exit 2
}
[[ "${CONFIRM_RESTORE:-}" == YES ]] || {
  printf 'Refusing restore. Set CONFIRM_RESTORE=YES to restore into %s.\n' "$restore_database" >&2
  exit 2
}

docker compose exec -T postgres psql \
  --username="$POSTGRES_USER" --dbname=postgres \
  -v ON_ERROR_STOP=1 \
  -c "DROP DATABASE IF EXISTS \"$restore_database\"" \
  -c "CREATE DATABASE \"$restore_database\""
docker compose exec -T postgres pg_restore \
  --username="$POSTGRES_USER" \
  --dbname="$restore_database" \
  --no-owner \
  --no-privileges \
  --exit-on-error < "$backup"
docker compose exec -T postgres psql \
  --username="$POSTGRES_USER" --dbname="$restore_database" \
  -v ON_ERROR_STOP=1 -Atqc 'SELECT current_database(), current_user'
printf 'Verified restore database: %s\n' "$restore_database"
