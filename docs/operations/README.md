# Operations

- **Status:** Accepted
- **Owner:** Project maintainer
- **Date:** 2026-12-10
- **Scope:** Local development, disposable Compose validation, recovery, and incidents
- **Verification:** `npm run docs:check`, targeted API tests, and each runbook's commands

This section is the operational source of truth for the Open Source repository.
It documents reproducible local procedures, not a production service
commitment. See [ADR-008](../decisions/ADR-008-operations.md).

## Boundary

- Direct API development uses SQLite; Compose provides a disposable PostgreSQL
  environment.
- Only synthetic, public, or explicitly authorized data may be used. Fixtures
  declare their source ([ADR-003](../decisions/ADR-003-data-policy.md)).
- `/health` is liveness. `/ready` and `/health/readiness` check dependencies.
- Logs are redacted and bounded; they must not contain secrets or sensitive
  payloads.
- The local worker demonstrates durable SQLite jobs, leases, retries,
  idempotency, and cooperative cancellation. It does not establish scaling,
  alert-routing, or on-call guarantees.

## Local Compose

```bash
cp .env.example .env
# Replace every CHANGE_ME value with a local-only value.
docker compose up --build
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/ready
docker compose down
```

Compose waits for PostgreSQL, applies migrations, and gates web startup on API
health. Use `docker compose down -v` only when intentionally discarding the
disposable database.

The demo seed is blocked unless `DEV_MODE=true` (also `1` or `yes`):

```bash
export DEV_MODE=true
export DEMO_PASSWORD='local-only-password'
uv run alembic upgrade head
uv run python -m scripts.seed
```

Never publish or reuse demo credentials. Keep all values in `.env` or the
operator's environment; do not commit them.

## Evidence boundary

Record the command variant, environment (without secrets), code revision,
migration revision, result, and limitations for every operational check.
Repository evidence can demonstrate local behavior only; it does not prove
clinical validity, external delivery, production readiness, retention, or
recovery objectives.

See [deployment](deployment-runbook.md), [backup and recovery](backup-recovery.md),
[observability](observability.md), and [data incidents](data-incident-runbook.md).
