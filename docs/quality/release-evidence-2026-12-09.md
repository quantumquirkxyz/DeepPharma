# Release evidence — 2026-12-09

## Executed evidence

| Area | Result | Evidence |
|---|---|---|
| API tests | PASS — 161 tests | `cd apps/api && uv run pytest` |
| API lint/format | PASS | `uv run ruff check .`; `uv run ruff format --check .` |
| Frontend lint/typecheck/build | PASS | `bun run lint`; `bun run typecheck`; `bun run build` |
| Frontend contract tests | PASS — 1 test | `bun run test` |
| Requirements traceability | PASS — 40 requirements, 87 scenarios/tests | `npm run traceability:requirements` |
| Security scan | PASS — 0 findings | `npm run security` |
| Backup/restore rollback | PASS — disposable PostgreSQL 16, forced post-check failure restored | `bash scripts/release-backup-check.sh` (sets `DISPOSABLE_BACKUP_TARGET=YES`, `PGUSER`, `PGDATABASE`, and starts PostgreSQL 16) |
| Browser E2E/accessibility | PASS — 4 Playwright tests | `bash scripts/release-e2e-check.sh` (sets `PLAYWRIGHT_RUNTIME_LIBS`/`LD_LIBRARY_PATH` and runs the web E2E server) |

## Remaining boundary

Institutional production approval, clinical validity, external SALMI integration,
and production RPO/RTO remain outside this local evidence run.
