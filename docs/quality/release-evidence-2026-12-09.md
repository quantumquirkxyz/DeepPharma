# Release evidence — 2026-12-09

## Executed evidence

| Area | Result | Evidence |
|---|---|---|
| API tests | PASS — 161 tests | `cd apps/api && uv run pytest` |
| API lint/format | PASS | `uv run ruff check .`; `uv run ruff format --check .` |
| Frontend lint/typecheck/build | PASS | `bun run lint`; `bun run typecheck`; `bun run build` |
| Requirements traceability | PASS — 40 requirements, 87 scenarios/tests | `npm run traceability:requirements` |
| Security scan | PASS — 0 findings | `npm run security` |
| Backup/restore rollback | PASS — disposable PostgreSQL 16, forced post-check failure restored | `scripts/backup-restore-smoke.sh` |

## Blocked evidence

Browser E2E/accessibility could not execute because the installed Chromium
headless binary requires `libnspr4.so`, which is absent from this environment.
The four browser tests therefore remain **unverified**, not passed.

Institutional production approval, clinical validity, external SALMI integration,
and production RPO/RTO remain outside this local evidence run.
