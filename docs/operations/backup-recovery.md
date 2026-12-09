# Backup and Recovery

**Status:** Local PostgreSQL backup/restore scripts and an isolated smoke test are present. Production storage, encryption and retention remain environment-owned.

## Requirements

- database and ML artifact backup;
- encryption and access control;
- documented retention;
- tested restoration;
- record of date, version, operator, and result;
- separation between synthetic and institutional data.

## Local Procedure

Use `scripts/backup-postgres.sh` to create a custom-format dump and verify it
with `pg_restore --list`. Use `CONFIRM_RESTORE=YES scripts/restore-postgres.sh`
to restore into an isolated database, then record the checksum and output of the
identity query. The scripts require the Compose PostgreSQL service and never print
`POSTGRES_PASSWORD`. Run `scripts/backup-restore-smoke.sh` with validation-only Compose credentials to exercise dump, isolated restore, and a query. The smoke test never uses production credentials or data.

## Minimum Evidence

1. create a backup;
2. restore in an isolated environment;
3. run compatible migrations;
4. verify health checks and expected data;
5. record the result and limitations.

## Staging Evidence (2026-12-03)

The backup/restore path is recorded as a local Compose operation using an
isolated database name and validation-only ephemeral credentials. The dump is
custom format, checked with `pg_restore --list`, restored only after
`CONFIRM_RESTORE=YES`, and verified with an identity query. Backup filenames,
checksums, passwords and signing keys are not persisted in this document.

The queue's SQLite job store is separate from the PostgreSQL backup scope; its
local persistence, leases, retries, idempotency and cancellation are covered by
module tests, not by a claim of production backup policy. Production recovery
must define whether and how that store is backed up.

## Controlled rollback rehearsal

The scripts fail closed unless the target is explicitly marked disposable:

```bash
DISPOSABLE_BACKUP_TARGET=YES PGDATABASE=deepharma PGUSER=deepharma \
  scripts/backup-restore-smoke.sh
```

The smoke path creates a custom-format dump, verifies its SHA-256 digest and
`pg_restore --list` output, restores to a different database, and records
redacted readiness, metrics, post-check, and cleanup lines. Set
`FORCE_POSTCHECK_FAILURE=YES` to exercise the deterministic failed-post-check
branch; it restores the verified dump again. A restore additionally requires
`CONFIRM_RESTORE=YES` and `DISPOSABLE_RESTORE_TARGET=YES`, and refuses to
restore into the source database. Passwords are supplied through the standard
PostgreSQL environment mechanism and are never written to evidence.

This is local rehearsal evidence only. It does not establish production
authority, retention, RPO, RTO, downtime, institutional readiness, or a live
registry/model rollback.

Initial targets and the secret/TLS boundary are documented in `docs/operations/secrets-tls-rpo-rto.md`; production owners must approve any target before adoption.
