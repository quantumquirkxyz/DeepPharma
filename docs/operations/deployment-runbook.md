# Deployment Runbook

**Status:** Local Docker/Compose and CI baseline implemented; production pending.

## Preconditions

- configuration supplied outside the repository;
- `SECRET_KEY` configured with a secure length;
- database accessible;
- identifiable code version;
- backup and rollback defined.

## Proposed Sequence

1. Validate configuration without printing secrets.
2. Run `alembic upgrade head`.
3. Run `GET /health` and `GET /ready`; readiness must include the database check.
4. Start the API and worker with identifiable versions.
5. Verify endpoints and the applied migration.
6. Record deployment evidence.

## Rollback

Do not run an automatic downgrade without a reviewed data strategy.
Rollback must define application, schema, and data compatibility.

## Local Compose Baseline

The repository provides `Dockerfile.api`, `Dockerfile.web`, and
`docker-compose.yml` for a non-production PostgreSQL target. Copy `.env.example`
to `.env`, generate a unique `SECRET_KEY`, and run `docker compose up --build`.
PostgreSQL readiness, API liveness/readiness, worker readiness, and web startup ordering are checked by Compose. CI additionally runs infrastructure validation, dependency/security scans, API tests and web lint/typecheck/build.

## Staging Record (2026-12-03)

The local Compose staging path used project `deeppharma-staging-20261203` with
loopback ports `18000` (API) and `13000` (web), database
`deeppharma_staging`, and non-secret validation placeholders supplied only for
that run. The run does not record password or signing-key values.

The staging run verified PostgreSQL health and applied Alembic migrations
`001_initial_schema` through `012_model_registry_and_drift`. API, worker and
web were healthy with zero restarts. `GET /health`, `GET /ready` and
`GET /health/readiness` returned HTTP 200; `/openapi.json` included the three
jobs routes (`POST /api/v1/jobs`, `GET /api/v1/jobs/{job_id}` and
`POST /api/v1/jobs/{job_id}/cancel`). Worker readiness and web dependency
ordering passed. The mounted queue directory and `jobs.sqlite3` were owned by
`appuser` (`10001:10001`), resolving the earlier SQLite permission failure.
Historical failed startup messages remain in the container log, but no current
worker log entries report a permission error. Migration tests cover isolated
upgrade and downgrade/re-upgrade; PostgreSQL migration execution passed through
`012` during this run.

Authentication is intentionally limited to local/demo or explicitly created test
identities. No institutional identity provider, institutional seed, or
production authorization assurance is included.

Production deployment still requires an approved secret store, TLS/reverse proxy,
resource limits, retention/RPO/RTO values, and an explicit rollback policy.
