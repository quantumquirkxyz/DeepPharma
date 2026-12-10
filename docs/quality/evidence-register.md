# Quality Evidence Register

**Status:** Repository evidence inventory reconciled 2026-12-09; this register
does not independently re-run or authenticate the commands named in its rows.
Rows marked pre-existing describe repository evidence, not functionality
delivered by issue #59. No production or institutional assurance is claimed.

| Evidence | Scope | Status | Source |
|---|---|---|---|
| Root npm test suite | repository skills and shared test contracts | Executed 2026-12-05; **PASS (859 passed, 0 failed, 0 cancelled, 0 skipped)**; advisory diagnostic output from governance fixtures does not change the result | command: `npm test` |
| API unit/integration and transactional dataset tests | repository API validation scope | Executed 2026-12-05; **PASS (105 passed)** in a clean isolated SQLite database; **coverage not recorded by the manifest**; **2 advisory deprecation warnings** (LangGraph allowed-objects default and FastAPI/Starlette HTTP 422 constant) | command: `cd apps/api && uv run pytest` |
| PostgreSQL append-only enforcement | migration 010 trigger/privilege/lock definition and SQLite-safe branch | **PASS in disposable Compose staging**: PostgreSQL migrations `001`–`012` executed; static migration-definition test **PASS**. No production or institutional assurance. | `apps/api/migrations/versions/010_append_only_postgres.py`, `apps/api/tests/test_migrations.py` |
| Frontend tests | web application | Executed 2026-12-05; **PASS (7 passed)** | command: `cd apps/web && bun test` |
| Frontend lint | web application | Executed 2026-12-03; **PASS** | command: `cd apps/web && bun lint` |
| Frontend production build | web application | Executed 2026-12-03; **PASS** | command: `cd apps/web && bun run build` |
| Frontend TypeScript check | web application | Executed 2026-12-03 with `bun typecheck`; **PASS** | command: `cd apps/web && bun typecheck` |
| Alembic migrations in SQLite | fresh clean isolated local schema through `012_model_registry_and_drift`, downgrade/re-upgrade | Executed 2026-12-03; **PASS** in clean isolated SQLite only | `apps/api/tests/test_migrations.py`; command: `cd apps/api && uv run pytest tests/test_migrations.py` |
| Migration lifecycle regression tests | SQLite `head` idempotence, 008 rollback/re-upgrade, 007/008 chain, full re-upgrade and schema checks including migration 012 | Executed 2026-12-03; **PASS (5 migration cases)** | `apps/api/tests/test_migrations.py`; included in the 105-test suite |
| Python compile check | API source and tests | Not rerun separately; imports and all 105 tests passed | command: `cd apps/api && uv run pytest` |
| Git diff whitespace check | repository change set | Executed 2026-12-03; **PASS** | command: `git diff --check` |
| Docker/CI infrastructure validation | Compose interpolation, required infrastructure files, shell syntax and secret-pattern scan | Executed 2026-12-03; **PASS** with ephemeral validation values; shellcheck unavailable and skipped | command: `POSTGRES_DB=deeppharma POSTGRES_USER=deeppharma POSTGRES_PASSWORD=validation-only-password SECRET_KEY=validation-only-secret-key ./scripts/validate-infrastructure.sh` |
| Local Compose staging | PostgreSQL, API, worker and web startup gates with loopback ports `18000`/`13000` and project `deeppharma-staging-20261203` | Executed 2026-12-03; **PASS**: all services healthy, zero restarts, migrations `001-012` applied, queue volume writable by `appuser`; historical failed startup logs retained, no current permission error | `docs/operations/README.md`; `docs/operations/deployment-runbook.md`; `docker compose -p deeppharma-staging-20261203 ps` |
| Health/readiness staging checks | PostgreSQL health gate, API `GET /health`, API `GET /ready`, `GET /health/readiness`, worker ready marker/process gate, jobs routes in `/openapi.json` and web dependency ordering | Executed 2026-12-03; **PASS**: all requested HTTP checks returned 200 and jobs routes were present; production monitoring remains **NOT RUN** | `docker-compose.yml`; `apps/api/tests/test_observability.py`; staging curl/OpenAPI evidence |
| Backup/restore smoke path | Custom dump, `pg_restore --list`, isolated named restore, identity query and no production credentials/data | Executed 2026-12-03; **PASS** with disposable Compose PostgreSQL and validation-only ephemeral credentials; artifact removed after teardown | `scripts/backup-restore-smoke.sh`; `docs/operations/backup-recovery.md` |
| Authentication staging boundary | Local/demo or explicitly created test identities only; no institutional provider or seed | **LIMITED**; institutional authentication and seed are **NOT RUN** and not claimed | `docs/operations/README.md`; `docs/operations/deployment-runbook.md` |
| Promotion LangGraph API tests | proposed promotion workflow contract | **NOT EXECUTED**; the implementation is not present in this baseline slice | issue #59 scope excludes feature implementation |
| Promotion web lint | proposed promotion dashboard | **NOT EXECUTED**; the implementation is not present in this baseline slice | issue #59 scope excludes feature implementation |
| Promotion web TypeScript check | proposed promotion dashboard | **NOT EXECUTED**; the implementation is not present in this baseline slice | issue #59 scope excludes feature implementation |
| Promotion dashboard/API contract | UI listing plus approve, publish, promote and rollback actions | **DESIGNED, NOT EXECUTED**; no runtime implementation is included in this baseline slice | issue #59 scope excludes feature implementation |
| Cases CP-CU01 through CP-CU19 | deferred acceptance catalog | The catalog remains designed; only the implemented slices listed below have executable coverage | `docs/quality/test-catalog.md` |
| SUS tests | CU-06 | Not executed | `docs/requirements/use-cases/CU-06.md` |
| Load/concurrency | performance NFR | Not executed; optimistic conflict behavior tested in isolated SQLite, no load claim | `docs/architecture/quality-scenarios.md`, command: `cd apps/api && uv run pytest` |
| External security | security and privacy | Not executed; API negative authorization tests are not an external security assessment | `docs/quality/test-plan.md` |
| ML model approval | reproducible report, comparison, human review | Not executed | `docs/decisions/DEC-002-ciclo-de-vida-ml.md` |
| Performance benchmark | environment, volume, percentiles, errors, and configuration | Not executed | `docs/decisions/DEC-007-medicion-de-rendimiento.md` |
| Partial inventory-read benchmark | 100 requests, TestClient, and in-memory SQLite | Partial; not an approved environment; historical artifact not present in this checkout | historical reference: `20261126` benchmark run |
| Complete local benchmark | Validation of 1,000 rows and 100 reads | Partial; environment not approved; historical artifact not present in this checkout | historical reference: `20261126` benchmark run |
| Approved HTTP evaluation benchmark | Initial concurrent measurement | Superseded; harness invalid; historical artifact not present in this checkout | historical reference: `20261126` benchmark run |
| Corrected HTTP evaluation benchmark | HTTP validation and concurrent-read measurement | Historical partial evidence; not rerun in this validation and not a production SLO | historical reference: `20261126` benchmark run |
| SUS evaluation | protocol, participants, tasks, instrument, and results | Not executed | `docs/decisions/DEC-007-evaluacion-sus-separada.md` |
| ML fallback | model failure/withdrawal, visible degradation, and recovery | Fallback and promotion remain designed, not executed in this baseline; real model inference and production recovery not verified | `docs/decisions/DEC-002-fallback-auditable-ml.md` |
| Risk lineage | origin, artifact, dataset, horizon, timestamp, and `traceId` | Not executed | `docs/decisions/DEC-002-trazabilidad-de-resultados-de-riesgo.md` |
| ML monitoring | quality, distribution, reference, and controlled change | Local drift comparison and persistence verified; production thresholds, alert routing and monitoring ownership not verified | `docs/decisions/DEC-008-monitoreo-de-deriva-ml.md` |
| ML reproducibility | code, dependencies, seed, configuration, dataset, and environment | Local deterministic pipeline and artifact metadata verified; institutional dataset, approved environment and release reproducibility not verified | `docs/decisions/DEC-002-reproducibilidad-de-experimentos-ml.md` |
| ML explainability | influential variables, limitations, and origin without causality | Operational feature-contribution payload verified; clinical validity and institutional review not verified | `docs/decisions/DEC-002-explicabilidad-operativa-ml.md` |
| Human review | prediction does not execute automatic actions and decision is audited | Not executed | `docs/decisions/DEC-006-revision-humana-obligatoria.md` |
| Reproducible ML pipeline (pre-existing evidence) | content-addressed dataset/config/artifact, temporal split, metrics, baseline and operational explanation | Pre-existing repository evidence; not delivered or revalidated by issue #59 | `apps/api/app/ml_pipeline.py`, `apps/api/tests/test_ml_pipeline.py` |
| Model registry and drift (pre-existing evidence) | auditable local lifecycle, hash-chained events, kill switch and numeric drift comparison | Pre-existing repository evidence; not delivered or revalidated by issue #59 | `apps/api/app/model_registry.py`, `apps/api/app/drift_monitoring.py`, `apps/api/tests/test_model_registry_and_drift.py` |
| Worker queue (pre-existing evidence) | durable SQLite jobs, idempotency, leases, retries, cancellation and cooperative worker | Pre-existing repository evidence; not delivered or revalidated by issue #59 | `apps/api/app/job_queue.py`, `apps/api/tests/test_job_queue.py` |
| Security hardening (pre-existing evidence) | opt-in issuer/audience/JTI/revocation checks, rate limiting, redaction and safe denial events | Pre-existing repository evidence; not delivered or revalidated by issue #59 | `apps/api/app/security_hardening.py`, `apps/api/tests/test_security_hardening.py` |
| Observability and readiness (pre-existing evidence) | structured redacted logs, correlation/trace headers, in-process metrics and database-backed `GET /ready` | Pre-existing repository evidence; not delivered or revalidated by issue #59 | `apps/api/app/observability.py`, `apps/api/app/main.py`, `apps/api/tests/test_observability.py` |
| Reports, datasets and users frontend (pre-existing evidence) | API-backed report/export, dataset validation and admin users/roles panels with explicit loading/empty/error states | Pre-existing repository evidence; not delivered or revalidated by issue #59 | `apps/web/app/WorkspacePanels.tsx`, `apps/web/test/`, commands below |
| Auditing (pre-existing evidence) | append-only inventory events, integrity chain, ORM mutation protection and compensating-record rule | Pre-existing repository evidence; not delivered or revalidated by issue #59 | `apps/api/tests/test_health.py`, command: `cd apps/api && uv run pytest` |
| Audit access | role, scope, rejection, and query traceability | Partial; negative cross-center authorization test executed, broader audit access/security not executed | `apps/api/tests/test_health.py`, command: `cd apps/api && uv run pytest` |
| Data separation | restricted original, minimal projection, and exceptional access | Not executed | `docs/decisions/DEC-003-dataset-original-restringido.md` |
| Restricted-data protection | encryption, access, auditing, and rotation without secrets in Git | Not executed | `docs/decisions/DEC-003-proteccion-de-datasets-restringidos.md` |
| Data incident | containment, evidence, assessment, communication, and recovery | Not executed | `docs/decisions/DEC-008-incidentes-de-datos.md` |
| Kill switch and rollback | permissions, deactivation, fallback, recovery, and auditing | Not executed | `docs/decisions/DEC-008-kill-switch-y-rollback.md` |

## Local release-candidate evidence — 2026-12-09 (issue #71)

Executed locally on the release-candidate branch. These rows record real runs only;
they are local/open-source evidence and do not establish external production readiness.
The release-candidate gate evaluates the open-source MVP scope. Deferred RF/RNF/SC rows remain visible in
[`artifacts/release-candidate-gate.json`](../../artifacts/release-candidate-gate.json),
but do not block this technical demo release. The gate remains blocked only when a technical check fails.
The ledger in
[`../requirements/requirements-traceability.json`](../requirements/requirements-traceability.json)
carries executed evidence.

| Evidence | Scope | Status | Source |
|---|---|---|---|
| Root npm test suite | repository skills and shared test contracts | Executed 2026-12-09; **PASS (863 passed, 0 failed)** | command: `npm test` |
| API tests | repository API validation scope | Executed 2026-12-09; **PASS (161 passed)** | command: `cd apps/api && uv run pytest` |
| API lint/format | Python style gates | Executed 2026-12-09; **PASS** | `uv run ruff check .`; `uv run ruff format --check .` |
| Frontend lint/typecheck/build/contract tests | web application | Executed 2026-12-09; **PASS** | `bun run lint`; `bun run typecheck`; `bun run build`; `bun run test` |
| Browser E2E | inventory panel flows | Executed 2026-12-09; **PASS (4/4 Playwright tests)** | command: `bash scripts/release-e2e-check.sh` |
| Accessibility E2E | keyboard-readable controls | Executed 2026-12-09; **PASS (1/1)** | command: `bash scripts/release-e2e-check.sh --grep keyboard` |
| Security scans | implementation and skill supply chain | Executed 2026-12-09; **PASS (0 findings; 1 suppressed finding via documented policy exception)** | `npm run security`; `npm run scan:skills` |
| Backup/restore rollback rehearsal | disposable PostgreSQL, forced post-check failure | Executed 2026-12-09; **PASS — rollback rehearsed, readiness=verified, production-readiness=unverified** | command: `bash scripts/release-backup-check.sh` |
| Local skill benchmark harness | 3 tasks, 9 runs | Executed 2026-12-09; **PASS (pass rate 1)**; local harness only — not the full performance environment of DEC-007 | command: `npm run benchmark` |
| Skill metrics collection | skill runtime metrics | Executed 2026-12-09; **PARTIAL — 0 samples, duration not available**; no performance claim | command: `npm run metrics` |
| Release-candidate gate | full manifest check suite | Executed 2026-12-09; **COMPLETED** for the open-source MVP technical scope; RF/RNF/SC acceptance cases remain deferred | command: `node scripts/release-candidate-gate.mjs` |

The PASS rows above establish local/open-source validation only. SUS, load/concurrency,
external security, ML model approval, the approved performance benchmark of DEC-007 and
human review remain **Not executed** (see the table above), and no external production readiness exists. Detailed commands and the open-source boundary are recorded in
[`release-evidence-2026-12-09.md`](release-evidence-2026-12-09.md).

## Promotion-slice boundary

The promotion contract is design-only in this baseline; no focused runtime tests were executed here.
They do not establish real model inference, registry publication, canary health,
deployment rollback, production PostgreSQL operations, external security assurance or
clinical suitability. See
[`../architecture/promotion-platform.md`](../architecture/promotion-platform.md)
for the authoritative design-only boundary.

## Implemented CU and scenario coverage

| Contract area | Implemented/covered cases | Evidence status |
|---|---|---|
| Dataset loading, schema validation and reproducible preprocessing | CU-01, CU-07, CU-08; executable primitives for JSON/CSV, duplicate/null/range checks, immutable schema versions, hashes and leakage rejection | **PASS**: 8 module tests; not a complete institutional data-ingestion workflow |
| Inventory, scope and audit | CU-05, CU-13; create/query/history, center isolation, optimistic versioning, idempotency and hash-chain checks | **PASS**: API suite plus disposable PostgreSQL Compose staging migrations and backup/restore smoke; production operations not claimed |
| Risk and alert consultation | CU-03, CU-04; manual run, `INDETERMINADO`, critical filtering and explicit empty state | **PASS**: 2 focused tests plus API regression coverage; not all deferred scenarios executed |
| External-source adapter seam | CU-09, CU-19; simulated adapter activation, diff, failure and stale fallback | **PASS**: 4 module tests; real external source not exercised |
| Promotion slice (pre-existing evidence) | RF-PROM-01..04; start/list, validation, fallback, human approval, publish, rollback, scoped access and idempotency | **DESIGNED, NOT EXECUTED** in issue #59; no runtime implementation is included |
| Deferred scenarios | CP-CU01..CP-CU19, including all `ESC-CUxx-nn` entries | Designed/documented only unless listed above; no claim of complete scenario execution |

## Historical source references

The original rubric minimums and Follow-up 3 architecture requirements are
represented by the technical gates in
[`../engineering/baseline-closure-checklist.md`](../engineering/baseline-closure-checklist.md)
and the current architecture documents. These references define expected
artifacts only; they are not execution evidence.

## Rule

A designed case is not evidence of compliance. Each new piece of evidence must
record the date, environment, version, input, result, status, and reproducible
artifact.
