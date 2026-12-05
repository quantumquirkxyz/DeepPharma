# Operations

**Status:** Local Docker/CI baseline and full Compose staging verified 2026-12-03; production values, operators and controls remain environment-owned.

This section documents configuration, migrations, deployment, observability,
backups, recovery, and incident response. The repository now includes a
PostgreSQL target in `docker-compose.yml`; SQLite remains the default local
development database when the API is run directly.

## Local Compose

1. Copy `.env.example` to `.env` and replace every `CHANGE_ME` value.
2. Start the stack with `docker compose up --build`.
3. Check `http://127.0.0.1:8000/health`, `http://127.0.0.1:8000/ready` and the web URL.
4. Stop it with `docker compose down`; use `-v` only when discarding data.

The API container runs Alembic migrations before Uvicorn. Compose health checks
gate API startup on PostgreSQL readiness and web startup on API health. Logs use
bounded JSON-file rotation and must not contain secrets or institutional data. The API emits redacted structured events with correlation/trace IDs and exposes bounded in-process request/workflow metrics. `/ready` includes dependency checks; `/health` is liveness only.

The local worker uses the durable SQLite queue seam with leases, retries, idempotency and cooperative cancellation. A shared broker/store, autoscaling, alert routing and on-call ownership are production work, not local evidence.

## Demo seed and operational evidence

The demo seed is a local-only fixture mechanism. It is **blocked outside
`DEV_MODE`**: `uv run python -m scripts.seed` must refuse to run unless
`DEV_MODE=true` (also accepts `1` or `yes`). Compose does not run the seed
automatically.

Use only non-production values when collecting local evidence:

```bash
export DEV_MODE=true
export DEMO_PASSWORD='local-only-password'
uv run alembic upgrade head
uv run python -m scripts.seed
```

The seed reports the local identity `farmaceutico.demo` and the password chosen
by `DEMO_PASSWORD`; its default is `demo-password`. These are synthetic demo
credentials, must not be reused or published, and must never be configured in a
production environment. `SECRET_KEY`, database credentials and any deployment
identity remain separate operator-managed values. Outside local development,
leave `DEV_MODE` unset/false and create test identities through a controlled
process.

For a reproducible CU03/CU04 evidence record, retain the command/environment
variant without secret values, migration revision, seed output counts, API/web
commit, and the following observable path:

1. `POST /token` authenticates the local demo identity.
2. The web **Configurar CU03** view submits `POST /api/v1/risk/runs` and records
   run state, processed/indeterminate counts and limitations.
3. The alert dashboard reads `GET /api/v1/alerts/dashboard`, including the
   explicit empty result when a filter has no matches.
4. Alert detail/history read `GET /api/v1/alerts/{id}` and
   `GET /api/v1/alerts/{id}/history`.
5. A review with a required observation submits `PATCH /api/v1/alerts/{id}`;
   retain the response and refreshed history, including the trace ID.

This evidence demonstrates a local synthetic workflow only. It does not prove
institutional authentication, clinical authorization, ML quality, production
readiness or external notification delivery.

## Staging Evidence (2026-12-03)

Local staging was exercised with Docker Compose using the isolated project
`deeppharma-staging-20261203`, API port `18000`, web port `13000`, database
`deeppharma_staging`, and validation-only ephemeral values for
`POSTGRES_PASSWORD` and `SECRET_KEY`. No secret value is recorded here.

The staging run built the images and PostgreSQL reached healthy state. The API
applied the complete Alembic chain `001_initial_schema` through
`012_model_registry_and_drift`. API, worker and web are healthy with zero
container restarts. `GET /health`, `GET /ready` and `GET /health/readiness`
returned HTTP 200, and `/openapi.json` exposes the `POST /api/v1/jobs`,
`GET /api/v1/jobs/{job_id}` and `POST /api/v1/jobs/{job_id}/cancel` routes.
The worker readiness marker and live process check also passed.

The queue volume is mounted at `/var/lib/deeppharma`; both that directory and
`jobs.sqlite3` were observed as owned by `appuser` (`10001:10001`), so the
previous `sqlite3.OperationalError: unable to open database file` is resolved
for this run. Container logs retain the historical failed startup attempts, but
no permission error appeared in the current log window.

Verification endpoints are `GET /health` for liveness, `GET /ready` and
`GET /health/readiness` for database-backed readiness. The worker health gate is
its ready marker plus live process check; the queue evidence covers durable
SQLite jobs, leases, retries, idempotency and cooperative cancellation.

Authentication is local-only evidence: `/token` requires a locally seeded demo
identity or explicitly created test identity. There is no institutional identity
provider, institutional user seed, or clinical authorization claim in this
staging run.

## Backups

`./scripts/backup-postgres.sh` creates and verifies a custom-format dump. Restore
is deliberately isolated to a named database and requires
`CONFIRM_RESTORE=YES`:

```bash
./scripts/backup-postgres.sh
CONFIRM_RESTORE=YES ./scripts/restore-postgres.sh backups/example.dump deeppharma_restore
```

The restore script prints the restored database identity; operators must still
record timestamp, artifact checksum, schema version, and result. The
`scripts/backup-restore-smoke.sh` command runs this sequence against a disposable
Compose project with validation-only credentials.

## Verification boundary

The local Compose files, health checks, worker, CI workflow and backup/restore scripts are implemented repository artifacts. `docker compose config --quiet`, shell syntax checks and infrastructure validation pass with non-secret ephemeral values. The API test suite has 98 passing tests and the frontend has 7 passing tests plus lint, typecheck and build checks. The PostgreSQL backup/restore smoke test and Docker image builds passed in the disposable local staging path with validation-only credentials; this does not claim production monitoring, retention, RPO/RTO, or production readiness.
