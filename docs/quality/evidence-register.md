# Quality Evidence Register

**Status:** Initial; executed evidence partially archived; not all cases have
been executed.

| Evidence | Scope | Status | Source |
|---|---|---|---|
| API unit/integration and transactional dataset tests | tracer bullet API, authorized dataset application, center isolation, rollback, append-only history, integrity, idempotency and optimistic concurrency | Executed 2026-12-02; **PASS (40 passed)** in isolated SQLite | `.reports/execution/20261202/api-pytest.txt` |
| PostgreSQL append-only enforcement | migration 010 trigger/privilege/lock definition and SQLite-safe branch | PostgreSQL execution **NOT RUN**; static migration-definition test **PASS** | `apps/api/migrations/versions/010_append_only_postgres.py`, `apps/api/tests/test_migrations.py` |
| Frontend lint | web application | Executed 2026-12-02; **PASS** | `.reports/execution/20261202/web-lint.txt` |
| Frontend production build | web application | Executed 2026-12-02; **PASS** | `.reports/execution/20261202/web-build.txt` |
| Frontend TypeScript check | web application | Executed 2026-12-02 with `npx tsc --noEmit`; **PASS** | `.reports/execution/20261202/web-typecheck.txt` |
| Alembic migrations in SQLite | fresh isolated local schema through `010_append_only_postgres`, downgrade/re-upgrade | Executed 2026-12-02; **PASS** in isolated SQLite only | `.reports/execution/20261202/alembic-upgrade-isolated.txt` |
| Migration lifecycle regression tests | SQLite `head` idempotence, 008 rollback/re-upgrade, 007/008 chain, full re-upgrade and 010 schema | Executed 2026-12-02; **PASS (4 migration cases)** | `apps/api/tests/test_migrations.py`, `.reports/execution/20261202/api-pytest.txt` |
| Python compile check | API source and tests | Executed 2026-12-02; **PASS** | `.reports/execution/20261202/api-compileall.txt` |
| Git diff whitespace check | repository change set | Executed 2026-12-02; **PASS** | `.reports/execution/20261202/git-diff-check.txt` |
| Cases CP-CU01 through CP-CU19 | academic catalog | Designed, not executed | `docs/quality/test-catalog.md` |
| SUS tests | CU-06 | Not executed | `docs/requirements/use-cases/CU-06.md` |
| Load/concurrency | performance NFR | Not executed; optimistic conflict behavior tested in isolated SQLite, no load claim | `docs/architecture/quality-scenarios.md`, `.reports/execution/20261202/api-pytest.txt` |
| External security | security and privacy | Not executed; API negative authorization tests are not an external security assessment | `docs/quality/test-plan.md` |
| ML model approval | reproducible report, comparison, human review | Not executed | `docs/adr/ADR-009-ciclo-de-vida-ml.md` |
| Performance benchmark | environment, volume, percentiles, errors, and configuration | Not executed | `docs/adr/ADR-022-medicion-de-rendimiento.md` |
| Partial inventory-read benchmark | 100 requests, TestClient, and in-memory SQLite | Partial; not an approved environment | `.reports/execution/20261126/benchmark-inventory-read.txt` |
| Complete local benchmark | Validation of 1,000 rows and 100 reads; p95 63,605 ms / 13,717 ms; 100% success | Partial; metrics meet initial thresholds, environment not approved | `.reports/execution/20261126/benchmark-full-mvp.txt` |
| Approved HTTP evaluation benchmark | Initial concurrent p95 measurement of 654,627 ms | Superseded; harness invalid because it created one client per request | `.reports/execution/20261126/benchmark-approved-http.txt` |
| Corrected HTTP evaluation benchmark | Validation p95 84,724 ms; concurrent-read p95 73,018 ms; sustained availability 100% | Executed; **PASS against initial thresholds** | `.reports/execution/20261126/benchmark-approved-http-final.txt` |
| SUS evaluation | protocol, participants, tasks, instrument, and results | Not executed | `docs/adr/ADR-023-evaluacion-sus-separada.md` |
| ML fallback | model failure/withdrawal, visible degradation, and recovery | Not executed | `docs/adr/ADR-024-fallback-auditable-ml.md` |
| Risk lineage | origin, artifact, dataset, horizon, timestamp, and `traceId` | Not executed | `docs/adr/ADR-025-trazabilidad-de-resultados-de-riesgo.md` |
| ML monitoring | quality, distribution, reference, and controlled change | Not executed | `docs/adr/ADR-026-monitoreo-de-deriva-ml.md` |
| ML reproducibility | code, dependencies, seed, configuration, dataset, and environment | Not executed | `docs/adr/ADR-027-reproducibilidad-de-experimentos-ml.md` |
| ML explainability | influential variables, limitations, and origin without causality | Not executed | `docs/adr/ADR-028-explicabilidad-operativa-ml.md` |
| Human review | prediction does not execute automatic actions and decision is audited | Not executed | `docs/adr/ADR-029-revision-humana-obligatoria.md` |
| Auditing | append-only inventory events, integrity chain, ORM mutation protection and compensating-record rule | Executed 2026-12-02; **PASS** for isolated SQLite/API scope; production security not claimed | `apps/api/tests/test_health.py`, `.reports/execution/20261202/api-pytest.txt` |
| Audit access | role, scope, rejection, and query traceability | Partial; negative cross-center authorization test executed, broader audit access/security not executed | `apps/api/tests/test_health.py`, `.reports/execution/20261202/api-pytest.txt` |
| Data separation | restricted original, minimal projection, and exceptional access | Not executed | `docs/adr/ADR-032-dataset-original-restringido.md` |
| Restricted-data protection | encryption, access, auditing, and rotation without secrets in Git | Not executed | `docs/adr/ADR-033-proteccion-de-datasets-restringidos.md` |
| Data incident | containment, evidence, assessment, communication, and recovery | Not executed | `docs/adr/ADR-034-incidentes-de-datos.md` |
| Kill switch and rollback | permissions, deactivation, fallback, recovery, and auditing | Not executed | `docs/adr/ADR-035-kill-switch-y-rollback.md` |

## Rule

A designed case is not evidence of compliance. Each new piece of evidence must
record the date, environment, version, input, result, status, and reproducible
artifact.
