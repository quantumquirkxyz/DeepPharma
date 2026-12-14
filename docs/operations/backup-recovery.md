# Backup and Recovery

- **Status:** Accepted
- **Owner:** Project maintainer
- **Date:** 2026-12-10
- **Scope:** Disposable local PostgreSQL backup and restore
- **Verification:** `scripts/backup-restore-smoke.sh` and `pg_restore --list`

This procedure covers local evidence only. Retention, encryption, recovery
objectives, and authority for a deployed service are environment decisions
outside this repository ([DEC-008](../decisions/DEC-008-operations.md)).

## Backup

```bash
./scripts/backup-postgres.sh
```

The script creates a custom-format dump and verifies it with `pg_restore --list`.
Record timestamp, code and schema revisions, checksum, result, and limitations.
Do not record passwords, signing keys, or sensitive payloads.

## Isolated restore

```bash
CONFIRM_RESTORE=YES ./scripts/restore-postgres.sh backups/example.dump deepharma_restore
```

Restore only to a named disposable database; never overwrite the source. Verify
identity, compatible migrations, health checks, and expected data.

## Rehearsal

```bash
DISPOSABLE_BACKUP_TARGET=YES PGDATABASE=deepharma PGUSER=deepharma \
  scripts/backup-restore-smoke.sh
```

The smoke path verifies digest, dump contents, isolated restore, post-check, and
cleanup. `FORCE_POSTCHECK_FAILURE=YES` exercises the failed post-check path. The
SQLite worker store is a separate local seam and is not covered by this
PostgreSQL backup.
