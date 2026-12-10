# Deployment Runbook

- **Status:** Accepted
- **Owner:** Project maintainer
- **Date:** 2026-12-10
- **Scope:** Local Docker Compose and CI validation
- **Verification:** Compose configuration, infrastructure validation, health checks, and migration tests

This is a local and disposable deployment procedure. Production deployment is
out of scope until secret storage, TLS, resource, retention, recovery, and
rollback controls are separately accepted ([DEC-008](../decisions/DEC-008-operations.md)).

## Procedure

1. Copy `.env.example` to `.env` and replace every `CHANGE_ME` value.
2. Run `docker compose config --quiet`.
3. Start with `docker compose up --build`.
4. Verify `GET /health`, `GET /ready`, and `GET /health/readiness`.
5. Verify the worker ready marker and web startup.
6. Record revision, migration head, checks, result, and limitations.
7. Stop with `docker compose down`; use `-v` only to discard disposable data.

Compose waits for PostgreSQL, applies Alembic migrations, gates web startup on
API health, and checks worker readiness. Authentication evidence is limited to
demo or explicitly created test identities.

## Rollback

Do not run an automatic downgrade. First determine application, schema, and data
compatibility, then restore into an isolated database using
[backup and recovery](backup-recovery.md). Record the decision and outcome.
