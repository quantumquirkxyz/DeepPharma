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
: "${POSTGRES_DB:?POSTGRES_DB must be set in .env or the environment}"
: "${POSTGRES_USER:?POSTGRES_USER must be set in .env or the environment}"
BACKUP_DIR="${BACKUP_DIR:-./backups}"
output="${1:-$BACKUP_DIR/deeppharma-$(date -u +%Y%m%dT%H%M%SZ).dump}"
mkdir -p "$(dirname "$output")"

if [[ "$output" == *$'\n'* || "$output" == *$'\r'* ]]; then
  printf '%s\n' 'Backup path must not contain newlines.' >&2
  exit 2
fi

temporary_output="$(mktemp "${output}.tmp.XXXXXX")"
cleanup() {
  rm -f -- "$temporary_output"
}
trap cleanup EXIT

docker compose exec -T postgres pg_dump \
  --format=custom \
  --no-owner \
  --no-privileges \
  --username="$POSTGRES_USER" \
  --dbname="$POSTGRES_DB" > "$temporary_output"

docker compose exec -T postgres pg_restore --list < "$temporary_output" >/dev/null
mv -- "$temporary_output" "$output"
sha256sum "$output"
printf 'Verified PostgreSQL backup: %s\n' "$output"
