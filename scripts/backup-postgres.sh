#!/usr/bin/env bash
set -Eeuo pipefail

if [[ "${DISPOSABLE_BACKUP_TARGET:-}" != "YES" ]]; then
  echo "refusing backup: set DISPOSABLE_BACKUP_TARGET=YES" >&2
  exit 2
fi

: "${PGHOST:=localhost}"
: "${PGPORT:=5432}"
: "${PGDATABASE:?PGDATABASE is required}"
: "${PGUSER:?PGUSER is required}"
: "${BACKUP_DIR:=artifacts/backup-recovery}"

mkdir -p "$BACKUP_DIR"
stamp="$(date -u +%Y%m%dT%H%M%SZ)"
dump="$BACKUP_DIR/${PGDATABASE}-${stamp}.dump"
manifest="$dump.manifest"

pg_dump --format=custom --file="$dump" --host="$PGHOST" --port="$PGPORT" \
  --username="$PGUSER" "$PGDATABASE"
pg_restore --list "$dump" >/dev/null
sha256sum "$dump" | awk '{print $1}' > "$dump.sha256"

cat > "$manifest" <<EOF
{"database":"$PGDATABASE","host":"$PGHOST","port":"$PGPORT","format":"custom","dump":"$dump","sha256":"$(cat "$dump.sha256")","createdAt":"$stamp"}
EOF
printf '%s\n' "$manifest"
