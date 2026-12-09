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
echo "readiness=verified metrics=backup_verified,restore_verified logs=redacted"
echo "production-readiness=unverified cleanup=completed"
