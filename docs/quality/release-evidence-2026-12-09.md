# Release evidence — 2026-12-09

## Executed evidence

| Area | Result | Evidence |
|---|---|---|
| Root npm test suite | PASS — 863 tests | `npm test` |
| API tests | PASS — 161 tests | `cd apps/api && uv run pytest` |
| API lint/format | PASS | `uv run ruff check .`; `uv run ruff format --check .` |
| Frontend lint/typecheck/build | PASS | `bun run lint`; `bun run typecheck`; `bun run build` |
| Frontend contract tests | PASS — 1 test | `bun run test` |
| Requirements traceability | PASS — 40 requirements, 87 scenarios/tests | `npm run traceability:requirements` |
| Security scan | PASS — 0 findings | `npm run security` |
| Skill supply-chain scan | PASS — 0 findings (1 suppressed via documented policy exception) | `npm run scan:skills` |
| Local skill benchmark | PASS — 3 tasks, 9 runs, pass rate 1; local harness only, not an approved performance environment | `npm run benchmark` |
| Skill metrics | PARTIAL — 0 samples, duration not available; no performance claim | `npm run metrics` |
| Backup/restore rollback | PASS — disposable PostgreSQL 16, forced post-check failure restored | `bash scripts/release-backup-check.sh` (sets `DISPOSABLE_BACKUP_TARGET=YES`, `PGUSER`, `PGDATABASE`, and starts PostgreSQL 16) |
| Browser E2E/accessibility | PASS — 4 Playwright tests | `bash scripts/release-e2e-check.sh` (sets `PLAYWRIGHT_RUNTIME_LIBS`/`LD_LIBRARY_PATH` and runs the web E2E server) |
| Release-candidate gate | **COMPLETED** for the open-source MVP technical scope; RF/RNF/SC acceptance cases deferred; external production readiness not claimed | `node scripts/release-candidate-gate.mjs` (writes `artifacts/release-candidate-gate.json`) |

## Remaining boundary

External production deployment, clinical validity, SALMI integration,
and production RPO/RTO remain outside this open-source MVP evidence run. SUS, load/concurrency,
external security, ML model approval, the ADR-022 approved performance benchmark and
human review remain not executed; the gate stays blocked until that evidence exists.
