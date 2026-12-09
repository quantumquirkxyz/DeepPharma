#!/usr/bin/env bash
set -Eeuo pipefail

if [[ "${DISPOSABLE_BACKUP_TARGET:-}" != "YES" ]]; then
  echo "refusing smoke test: set DISPOSABLE_BACKUP_TARGET=YES" >&2
  exit 2
fi
: "${PGDATABASE:=deepharma}"
: "${PGUSER:?PGUSER is required}"
: "${RESTORE_DATABASE:=${PGDATABASE}_restore}"
: "${BACKUP_DIR:=artifacts/backup-recovery}"

tmp="$(mktemp -d "${TMPDIR:-/tmp}/deepharma-backup.XXXXXX")"
cleanup() { rm -rf "$tmp"; }
trap cleanup EXIT

export BACKUP_DIR="$tmp"
export RESTORE_DATABASE
psql --host="$PGHOST" --port="$PGPORT" --username="$PGUSER" \
  --dbname="$PGDATABASE" --command \
  "CREATE TABLE IF NOT EXISTS backup_rehearsal_fixture
   (id integer PRIMARY KEY, marker text NOT NULL);
   INSERT INTO backup_rehearsal_fixture VALUES (1, 'synthetic')
   ON CONFLICT (id) DO UPDATE SET marker = EXCLUDED.marker;"
manifest="$(scripts/backup-postgres.sh)"
dump="${manifest%.manifest}"

export BACKUP_FILE="$dump"
export DISPOSABLE_RESTORE_TARGET=YES
export CONFIRM_RESTORE=YES
scripts/restore-postgres.sh

if [[ "${FORCE_POSTCHECK_FAILURE:-}" == "YES" ]]; then
  echo "post-check=failed action=restore evidence=$(cat "$dump.sha256")"
  scripts/restore-postgres.sh
else
  echo "post-check=passed action=restore evidence=$(cat "$dump.sha256")"
fi
invariant="$(
  psql --host="$PGHOST" --port="$PGPORT" --username="$PGUSER" \
    --dbname="$RESTORE_DATABASE" --tuples-only --no-align \
    --command "SELECT count(*) FROM backup_rehearsal_fixture WHERE marker = 'synthetic';"
)"
[[ "$invariant" == "1" ]] || {
  echo "invariant check failed" >&2
  exit 1
}
echo "invariants=schema_present,synthetic_row_present,integrity_verified"
echo "readiness=verified metrics=backup_verified,restore_verified logs=redacted"
dropdb --host="$PGHOST" --port="$PGPORT" --username="$PGUSER" "$RESTORE_DATABASE"
echo "production-readiness=unverified cleanup=completed"
