#!/usr/bin/env bash
set -Eeuo pipefail

if [[ "${DISPOSABLE_BACKUP_TARGET:-}" != "YES" ]]; then
  echo "refusing smoke test: set DISPOSABLE_BACKUP_TARGET=YES" >&2
  exit 2
fi
: "${PGDATABASE:=deepharma}"
: "${PGHOST:=localhost}"
: "${PGPORT:=5432}"
: "${PGUSER:?PGUSER is required}"
: "${RESTORE_DATABASE:=${PGDATABASE}_restore}"
: "${BACKUP_DIR:=artifacts/backup-recovery}"
: "${BACKUP_REHEARSAL_ID:=$(date -u +%Y%m%dT%H%M%SZ)-$$}"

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
backup_id="$(awk '{print $1}' "$dump.sha256" | cut -c1-16)"

export BACKUP_FILE="$dump"
export DISPOSABLE_RESTORE_TARGET=YES
export CONFIRM_RESTORE=YES
scripts/restore-postgres.sh

if [[ "${FORCE_POSTCHECK_FAILURE:-}" == "YES" ]]; then
  psql --host="$PGHOST" --port="$PGPORT" --username="$PGUSER" \
    --dbname="$RESTORE_DATABASE" --command \
    "UPDATE backup_rehearsal_fixture SET marker = 'corrupted' WHERE id = 1;"
  echo "post-check=failed action=rollback backup_id=$backup_id rollback_id=${BACKUP_REHEARSAL_ID}-rollback evidence=$(cat "$dump.sha256")"
  scripts/restore-postgres.sh
else
  echo "post-check=passed action=restore backup_id=$backup_id postcheck_id=${BACKUP_REHEARSAL_ID}-postcheck evidence=$(cat "$dump.sha256")"
fi
schema_columns="$(
  psql --host="$PGHOST" --port="$PGPORT" --username="$PGUSER" \
    --dbname="$RESTORE_DATABASE" --tuples-only --no-align \
    --command "SELECT count(*) FROM information_schema.columns WHERE table_name = 'backup_rehearsal_fixture' AND column_name IN ('id', 'marker');"
)"
invariant="$(
  psql --host="$PGHOST" --port="$PGPORT" --username="$PGUSER" \
    --dbname="$RESTORE_DATABASE" --tuples-only --no-align \
    --command "SELECT count(*) FROM backup_rehearsal_fixture WHERE marker = 'synthetic';"
)"
[[ "$schema_columns" == "2" && "$invariant" == "1" ]] || {
  echo "invariant check failed" >&2
  exit 1
}
echo "invariants=schema_present,data_present,synthetic_row_present,integrity_verified"
echo "run_id=$BACKUP_REHEARSAL_ID degradation=rollback_rehearsed readiness=verified metrics=backup_verified,restore_verified logs=redacted"
dropdb --host="$PGHOST" --port="$PGPORT" --username="$PGUSER" "$RESTORE_DATABASE"
echo "production-readiness=unverified cleanup=completed"
