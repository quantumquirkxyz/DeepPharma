# Quality Evidence Register

**Status:** Final local validation reconciled 2026-12-05; execution evidence is recorded below. No production or institutional assurance is claimed.

| Evidence | Scope | Status | Source |
|---|---|---|---|
| Root npm test suite | repository skills and shared test contracts | Executed 2026-12-05; **PASS (833 passed, 0 failed, 0 cancelled, 0 skipped)**; advisory diagnostic output from governance fixtures does not change the result | command: `npm test` |
| API unit/integration and transactional dataset tests | data pipeline, inventory, risk, alerts, authorization, audit, migrations, promotion, ML pipeline, registry/drift, queue, observability, security hardening and runtime helpers | Executed 2026-12-05; **PASS (102 passed)** in a clean isolated SQLite database; **88% total coverage**; **2 advisory deprecation warnings** (LangGraph allowed-objects default and FastAPI/Starlette HTTP 422 constant) | command: `cd apps/api && uv run pytest --cov=app --cov-report=term-missing` |
| PostgreSQL append-only enforcement | migration 010 trigger/privilege/lock definition and SQLite-safe branch | **PASS in disposable Compose staging**: PostgreSQL migrations `001`–`012` executed; static migration-definition test **PASS**. No production or institutional assurance. | `apps/api/migrations/versions/010_append_only_postgres.py`, `apps/api/tests/test_migrations.py` |
| Frontend tests | web application | Executed 2026-12-05; **PASS (7 passed)** | command: `cd apps/web && bun test` |
| Frontend lint | web application | Executed 2026-12-03; **PASS** | command: `cd apps/web && bun lint` |
| Frontend production build | web application | Executed 2026-12-03; **PASS** | command: `cd apps/web && bun run build` |
| Frontend TypeScript check | web application | Executed 2026-12-03 with `bun typecheck`; **PASS** | command: `cd apps/web && bun typecheck` |
| Alembic migrations in SQLite | fresh clean isolated local schema through `012_model_registry_and_drift`, downgrade/re-upgrade | Executed 2026-12-03; **PASS** in clean isolated SQLite only | `apps/api/tests/test_migrations.py`; command: `cd apps/api && uv run pytest tests/test_migrations.py` |
| Migration lifecycle regression tests | SQLite `head` idempotence, 008 rollback/re-upgrade, 007/008 chain, full re-upgrade and schema checks including migration 012 | Executed 2026-12-03; **PASS (5 migration cases)** | `apps/api/tests/test_migrations.py`; included in the 102-test suite |
| Python compile check | API source and tests | Not rerun separately; imports and all 102 tests passed | command: `cd apps/api && uv run pytest` |
| Git diff whitespace check | repository change set | Executed 2026-12-03; **PASS** | command: `git diff --check` |
| Docker/CI infrastructure validation | Compose interpolation, required infrastructure files, shell syntax and secret-pattern scan | Executed 2026-12-03; **PASS** with ephemeral validation values; shellcheck unavailable and skipped | command: `POSTGRES_DB=deeppharma POSTGRES_USER=deeppharma POSTGRES_PASSWORD=validation-only-password SECRET_KEY=validation-only-secret-key ./scripts/validate-infrastructure.sh` |
| Local Compose staging | PostgreSQL, API, worker and web startup gates with loopback ports `18000`/`13000` and project `deeppharma-staging-20261203` | Executed 2026-12-03; **PASS**: all services healthy, zero restarts, migrations `001-012` applied, queue volume writable by `appuser`; historical failed startup logs retained, no current permission error | `docs/operations/README.md`; `docs/operations/deployment-runbook.md`; `docker compose -p deeppharma-staging-20261203 ps` |
| Health/readiness staging checks | PostgreSQL health gate, API `GET /health`, API `GET /ready`, `GET /health/readiness`, worker ready marker/process gate, jobs routes in `/openapi.json` and web dependency ordering | Executed 2026-12-03; **PASS**: all requested HTTP checks returned 200 and jobs routes were present; production monitoring remains **NOT RUN** | `docker-compose.yml`; `apps/api/tests/test_observability.py`; staging curl/OpenAPI evidence |
| Backup/restore smoke path | Custom dump, `pg_restore --list`, isolated named restore, identity query and no production credentials/data | Executed 2026-12-03; **PASS** with disposable Compose PostgreSQL and validation-only ephemeral credentials; artifact removed after teardown | `scripts/backup-restore-smoke.sh`; `docs/operations/backup-recovery.md` |
| Authentication staging boundary | Local/demo or explicitly created test identities only; no institutional provider or seed | **LIMITED**; institutional authentication and seed are **NOT RUN** and not claimed | `docs/operations/README.md`; `docs/operations/deployment-runbook.md` |
| Promotion LangGraph API tests | validation rejection, listing, scoped access, metric evaluation, approved/unapproved fallback, human review, publication, idempotency, hash-chained history and rollback | Included in the full suite; **PASS (9 passed)** in clean isolated SQLite; one advisory LangGraph deprecation warning | `apps/api/tests/test_promotion.py`; command: `cd apps/api && uv run pytest tests/test_promotion.py` |
| Promotion web lint | Next.js `PromotionDashboard`, `RunsPanel` and App Router | Executed 2026-12-03; **PASS** | command: `cd apps/web && bun lint` |
| Promotion web TypeScript check | Next.js app types | Executed 2026-12-03; **PASS** | command: `cd apps/web && bun typecheck` |
| Promotion dashboard/API contract | UI listing plus approve, publish, promote and rollback actions | **IMPLEMENTED**; `RunsPanel` calls the real API endpoints with a required reason and idempotency key, then reflects the API response; query/mutation errors remain visible | `apps/web/app/PromotionDashboard.tsx`, `apps/web/app/RunsPanel.tsx`, `apps/api/app/promotion.py` |
| Cases CP-CU01 through CP-CU19 | academic catalog | The catalog remains designed; only the implemented slices listed below have executable coverage | `docs/quality/test-catalog.md` |
| SUS tests | CU-06 | Not executed | `docs/requirements/use-cases/CU-06.md` |
| Load/concurrency | performance NFR | Not executed; optimistic conflict behavior tested in isolated SQLite, no load claim | `docs/architecture/quality-scenarios.md`, command: `cd apps/api && uv run pytest` |
| External security | security and privacy | Not executed; API negative authorization tests are not an external security assessment | `docs/quality/test-plan.md` |
| ML model approval | reproducible report, comparison, human review | Not executed | `docs/adr/ADR-009-ciclo-de-vida-ml.md` |
| Performance benchmark | environment, volume, percentiles, errors, and configuration | Not executed | `docs/adr/ADR-022-medicion-de-rendimiento.md` |
| Partial inventory-read benchmark | 100 requests, TestClient, and in-memory SQLite | Partial; not an approved environment; historical artifact not present in this checkout | historical reference: `20261126` benchmark run |
| Complete local benchmark | Validation of 1,000 rows and 100 reads | Partial; environment not approved; historical artifact not present in this checkout | historical reference: `20261126` benchmark run |
| Approved HTTP evaluation benchmark | Initial concurrent measurement | Superseded; harness invalid; historical artifact not present in this checkout | historical reference: `20261126` benchmark run |
| Corrected HTTP evaluation benchmark | HTTP validation and concurrent-read measurement | Historical partial evidence; not rerun in this validation and not a production SLO | historical reference: `20261126` benchmark run |
| SUS evaluation | protocol, participants, tasks, instrument, and results | Not executed | `docs/adr/ADR-023-evaluacion-sus-separada.md` |
| ML fallback | model failure/withdrawal, visible degradation, and recovery | Local fallback and promotion paths verified; real model inference and production recovery not verified | `docs/adr/ADR-024-fallback-auditable-ml.md` |
| Risk lineage | origin, artifact, dataset, horizon, timestamp, and `traceId` | Not executed | `docs/adr/ADR-025-trazabilidad-de-resultados-de-riesgo.md` |
| ML monitoring | quality, distribution, reference, and controlled change | Local drift comparison and persistence verified; production thresholds, alert routing and monitoring ownership not verified | `docs/adr/ADR-026-monitoreo-de-deriva-ml.md` |
| ML reproducibility | code, dependencies, seed, configuration, dataset, and environment | Local deterministic pipeline and artifact metadata verified; institutional dataset, approved environment and release reproducibility not verified | `docs/adr/ADR-027-reproducibilidad-de-experimentos-ml.md` |
| ML explainability | influential variables, limitations, and origin without causality | Operational feature-contribution payload verified; clinical validity and institutional review not verified | `docs/adr/ADR-028-explicabilidad-operativa-ml.md` |
| Human review | prediction does not execute automatic actions and decision is audited | Not executed | `docs/adr/ADR-029-revision-humana-obligatoria.md` |
| Reproducible ML pipeline | content-addressed dataset/config/artifact, temporal split, metrics, baseline and operational explanation | Executed 2026-12-03; **PASS** module tests; local deterministic implementation only | `apps/api/app/ml_pipeline.py`, `apps/api/tests/test_ml_pipeline.py` |
| Model registry and drift | auditable local lifecycle, hash-chained events, kill switch and numeric drift comparison | Executed 2026-12-03; **PASS** module/database tests; no external registry or production monitor | `apps/api/app/model_registry.py`, `apps/api/app/drift_monitoring.py`, `apps/api/tests/test_model_registry_and_drift.py` |
| Worker queue | durable SQLite jobs, idempotency, leases, retries, cancellation and cooperative worker | Executed 2026-12-03; **PASS** module tests; multi-process production store/operations pending | `apps/api/app/job_queue.py`, `apps/api/tests/test_job_queue.py` |
| Security hardening | opt-in issuer/audience/JTI/revocation checks, rate limiting, redaction and safe denial events | Executed 2026-12-03; **PASS** module tests; shared revocation/rate-limit store and external assessment pending | `apps/api/app/security_hardening.py`, `apps/api/tests/test_security_hardening.py` |
| Observability and readiness | structured redacted logs, correlation/trace headers, in-process metrics and database-backed `GET /ready` | Executed 2026-12-03; **PASS** module/API tests; production collector, dashboards and SLOs pending | `apps/api/app/observability.py`, `apps/api/app/main.py`, `apps/api/tests/test_observability.py` |
| Reports, datasets and users frontend | API-backed report/export, dataset validation and admin users/roles panels with explicit loading/empty/error states | Executed 2026-12-05; **PASS (7 frontend tests)** plus lint/typecheck/build | `apps/web/app/WorkspacePanels.tsx`, `apps/web/test/`, commands below |
| Auditing | append-only inventory events, integrity chain, ORM mutation protection and compensating-record rule | Executed 2026-12-02; **PASS** for isolated SQLite/API scope; production security not claimed | `apps/api/tests/test_health.py`, command: `cd apps/api && uv run pytest` |
| Audit access | role, scope, rejection, and query traceability | Partial; negative cross-center authorization test executed, broader audit access/security not executed | `apps/api/tests/test_health.py`, command: `cd apps/api && uv run pytest` |
| Data separation | restricted original, minimal projection, and exceptional access | Not executed | `docs/adr/ADR-032-dataset-original-restringido.md` |
| Restricted-data protection | encryption, access, auditing, and rotation without secrets in Git | Not executed | `docs/adr/ADR-033-proteccion-de-datasets-restringidos.md` |
| Data incident | containment, evidence, assessment, communication, and recovery | Not executed | `docs/adr/ADR-034-incidentes-de-datos.md` |
| Kill switch and rollback | permissions, deactivation, fallback, recovery, and auditing | Not executed | `docs/adr/ADR-035-kill-switch-y-rollback.md` |

## Promotion-slice boundary

The focused tests prove the local API state transitions and persistence only.
They do not establish real model inference, registry publication, canary health,
deployment rollback, production PostgreSQL operations, external security assurance or
institutional/clinical suitability. See
[`../architecture/promotion-platform.md`](../architecture/promotion-platform.md)
for the authoritative implementation boundary.

## Implemented CU and scenario coverage

| Contract area | Implemented/covered cases | Evidence status |
|---|---|---|
| Dataset loading, schema validation and reproducible preprocessing | CU-01, CU-07, CU-08; executable primitives for JSON/CSV, duplicate/null/range checks, immutable schema versions, hashes and leakage rejection | **PASS**: 8 module tests; not a complete institutional data-ingestion workflow |
| Inventory, scope and audit | CU-05, CU-13; create/query/history, center isolation, optimistic versioning, idempotency and hash-chain checks | **PASS**: API suite plus disposable PostgreSQL Compose staging migrations and backup/restore smoke; production operations not claimed |
| Risk and alert consultation | CU-03, CU-04; manual run, `INDETERMINADO`, critical filtering and explicit empty state | **PASS**: 2 focused tests plus API regression coverage; not all academic scenarios executed |
| External-source adapter seam | CU-09, CU-19; simulated adapter activation, diff, failure and stale fallback | **PASS**: 4 module tests; real external source not exercised |
| Promotion slice | RF-PROM-01..04; start/list, validation, fallback, human approval, publish, rollback, scoped access and idempotency | **PASS**: 9 focused tests in isolated SQLite; no real model, registry, canary or deployment rollback |
| Academic scenarios | CP-CU01..CP-CU19, including all `ESC-CUxx-nn` entries | Designed/documented only unless listed above; no claim of complete scenario execution |

## Follow-up PDFs

`docs/follow-ups/Seguimiento-1.pdf`, `Seguimiento-2.pdf` and
`Seguimiento-3.pdf` are present and tracked in the documentation inventory as
academic deliverables. They document CU-01..CU-06, the CU-04 interaction
scenarios and the conceptual architecture views; they are not implementation
or production evidence. Their SHA-256 values are recorded in the follow-up
index.

## Rule

A designed case is not evidence of compliance. Each new piece of evidence must
record the date, environment, version, input, result, status, and reproducible
artifact.
