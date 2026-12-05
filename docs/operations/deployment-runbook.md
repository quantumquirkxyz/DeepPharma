# Deployment Runbook

**Status:** Operational proposal accepted for the local environment; production pending.

## Preconditions

- configuration supplied outside the repository;
- `SECRET_KEY` configured with a secure length;
- database accessible;
- identifiable code version;
- backup and rollback defined.

## Proposed Sequence

1. Validate configuration without printing secrets.
2. Run `alembic upgrade head`.
3. Run health/readiness checks.
4. Start the API and worker with identifiable versions.
5. Verify endpoints and the applied migration.
6. Record deployment evidence.

## Rollback

Do not run an automatic downgrade without a reviewed data strategy.
Rollback must define application, schema, and data compatibility.

## Pending Work

- target environment;
- Docker/Compose or platform;
- separate health/readiness checks;
- observability;
- backups and RPO/RTO;
- rollback policy.
