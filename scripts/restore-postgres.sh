#!/usr/bin/env bash
set -Eeuo pipefail

if [[ "${CONFIRM_RESTORE:-}" != "YES" || "${DISPOSABLE_RESTORE_TARGET:-}" != "YES" ]]; then
  echo "refusing restore: set CONFIRM_RESTORE=YES and DISPOSABLE_RESTORE_TARGET=YES" >&2
  exit 2
fi

: "${BACKUP_FILE:?BACKUP_FILE is required}"
: "${PGDATABASE:?PGDATABASE is required}"
: "${RESTORE_DATABASE:?RESTORE_DATABASE is required}"
: "${PGHOST:=localhost}"
: "${PGPORT:=5432}"
: "${PGUSER:?PGUSER is required}"

[[ "$RESTORE_DATABASE" != "$PGDATABASE" ]] || {
  echo "refusing restore: RESTORE_DATABASE must differ from PGDATABASE" >&2
  exit 2
}
[[ -f "$BACKUP_FILE" ]] || { echo "backup does not exist" >&2; exit 2; }
[[ -f "$BACKUP_FILE.sha256" ]] || { echo "backup digest does not exist" >&2; exit 2; }
sha256sum --check "$BACKUP_FILE.sha256" >/dev/null
pg_restore --list "$BACKUP_FILE" >/dev/null

createdb --if-not-exists --host="$PGHOST" --port="$PGPORT" --username="$PGUSER" "$RESTORE_DATABASE"
pg_restore --clean --if-exists --no-owner --dbname="$RESTORE_DATABASE" \
  --host="$PGHOST" --port="$PGPORT" --username="$PGUSER" "$BACKUP_FILE"

printf 'restored database=%s sha256=%s\n' "$RESTORE_DATABASE" \
  "$(awk '{print $1}' "$BACKUP_FILE.sha256")"
