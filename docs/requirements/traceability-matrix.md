# Traceability matrix

**Version:** 0.5
**Status:** Final local validation reconciled 2026-12-05; latest local implementation is verified, while institutional and production controls remain pending

## 0. Implemented repository slices

| Contract area | Code/endpoint | CU/scenarios | Evidence and boundary |
|---|---|---|---|
| Dataset loading, validation and preprocessing | `apps/api/app/data_pipeline.py` | CU-01, CU-07, CU-08 | Module tests pass within the 102-test API suite; primitives only, not complete institutional ingestion |
| Inventory and audit | `apps/api/app/inventory.py`, `apps/api/app/risk.py` | CU-05, CU-13; selected `ESC-CU04` audit paths | **102 API tests pass with 88% total coverage** in clean isolated SQLite; **2 advisory deprecation warnings**; PostgreSQL Compose staging migrations `001`–`012` and backup/restore smoke passed with ephemeral credentials, without production assurance |
| Risk run and dashboard | `POST /api/v1/risk/runs`, `GET /api/v1/alerts/dashboard` | CU-03, CU-04; manual/indeterminate and critical/empty scenarios | 2 focused tests pass plus API regression tests; remaining academic scenarios pending |
| External integration seam | `apps/api/app/integrations.py` | CU-09, CU-19 | 4 module tests pass with a simulated adapter; no real source contract verified |
| Reports and exports | `apps/api/app/reports.py` | CU-17 | Endpoint code exists; no dedicated report/export acceptance test was executed |
| Reproducible ML pipeline | `apps/api/app/ml_pipeline.py` | CU-02, CU-10, CU-11 | **Implemented and module-tested**: temporal split, seed/configuration/dataset/artifact digests, metrics, baseline and operational explanation; no institutional or clinical validity claim |
| Model registry and drift | `apps/api/app/model_registry.py`, `apps/api/app/drift_monitoring.py`, migration `012_model_registry_and_drift` | RF-02, RF-10, RF-11, RNF-14 | **Implemented and tested locally**: lifecycle, hash-chained events, kill switch and persisted drift observations; no external registry, alerting or production monitor |
| Worker queue | `apps/api/app/job_queue.py` | RF-02, RNF-14 | **Implemented and tested locally**: durable SQLite queue, leases, retries, idempotency and cancellation; production broker/store and worker operations pending |
| Observability/readiness | `apps/api/app/observability.py`, `GET /ready` | RNF-10, RNF-14 | **Implemented and tested locally**: redacted structured logs, trace/correlation headers, in-process metrics and database readiness; collector, dashboards, SLOs and on-call ownership pending |
| Reports, datasets and users frontend | `apps/web/app/WorkspacePanels.tsx`, reports/admin/dataset routes | CU-01, CU-13, CU-17, CU-18 | **Implemented and verified** with 7 frontend tests, lint, typecheck and production build; browser acceptance, institutional roles and production identity integration pending |

## 0.1 Implemented promotion slice

| Implemented contract | Code/endpoint | Requirement relation | Evidence |
|---|---|---|---|
| Validate and persist a run | `apps/api/app/promotion.py`; `POST /api/v1/promotions/runs` | RF-PROM-01 | `apps/api/tests/test_promotion.py`; 9 focused tests pass in isolated SQLite |
| List durable promotion runs for the dashboard | `GET /api/v1/promotions/runs`; `PromotionDashboard` client transformation | RF-PROM-01, RF-11 | API route and UI request are implemented; focused API tests cover persistence, not browser execution |
| Evaluate ML metric or approved deterministic fallback | LangGraph `evaluation` node | RF-PROM-02, RF-03, RF-12 | `test_configured_fallback_is_explicit_and_reviewable`; `test_unconfigured_fallback_blocks_without_publishing` |
| Human review | `POST /api/v1/promotions/runs/{run_id}/approve` and compatibility route `/promote` | RF-PROM-03 | `test_approval_requires_mutation_scope_and_publish_is_separate`; actor, reason and hash-chained event are persisted |
| Publication marker | `POST /api/v1/promotions/runs/{run_id}/publish` and `/promote` without `approved` | RF-PROM-03 | Same focused test; `PROMOVIDO` is a durable local marker, not registry publication |
| Rollback marker | `POST /api/v1/promotions/runs/{run_id}/rollback` | RF-PROM-04, RNF-14 | `test_happy_path_requires_human_review_then_promotes_and_rolls_back`; not deployment rollback |

This slice is local/synchronous and does not prove production publication,
registry integration, canary monitoring, or institutional authorization.

## 1. Requirements traceability

The final local validation is verified by the root npm suite (**833 passed**), **102 API tests** with 88% total coverage and 2 advisory deprecation warnings, and **7 frontend tests**. “Implemented” below means repository behavior covered by local checks; it does not mean institutional approval, production deployment, clinical validation or an external security assessment.

| Need | Feature | Requirement | Use case | Scenario | Designed test/evidence |
|---|---|---|---|---|---|
| NEC-01 Anticipate shortages | CAR-01 Risk prediction | RF-03,RNF-03,RNF-12,RNF-14 | CU-03 | ESC-CU03-01..05 | CP-CU03-01; not executed |
| NEC-02 Know current inventory | CAR-02 Inventory management | RF-05,RNF-05 | CU-05,CU-13 | ESC-CU05-01 | CP-CU05-01; not executed |
| NEC-03 Use reliable historical data | CAR-03 Data quality | RF-01,RF-07,RF-08 | CU-01,CU-07,CU-08 | ESC-CU01-01,ESC-CU07-01 | CP-CU01-01,CP-CU07-01; not executed |
| NEC-04 Evaluate models | CAR-04 ML lifecycle | RF-02,RF-10,RF-11 | CU-02,CU-10,CU-11 | ESC-CU02-01,ESC-CU10-01 | CP-CU02-01,CP-CU10-01; not executed |
| NEC-05 Act on risks | CAR-05 Actionable alerts | RF-04,RF-12,RF-13,RF-14,RNF-12,RNF-14,RNF-15,RNF-18 | CU-04,CU-14,CU-15,CU-16 | ESC-CU04-01..06 | CP-CU04-01; designed/documentary evidence; execution pending |
| NEC-06 Validate usability | CAR-06 Product evaluation | RF-06,RNF-06 | CU-06 | ESC-CU06-01 | CP-CU06-01; not executed |
| NEC-07 Integrate sources | CAR-07 Interoperability | RF-09,RF-18,RNF-09 | CU-09,CU-19 | ESC-CU09-01 | CP-CU09-01; not executed |
| NEC-08 Protect information | CAR-08 Access and audit | RF-17,RNF-18,RNF-19 | CU-18 | ESC-CU18-01 | CP-CU18-01; designed/documentary evidence; execution pending |
| NEC-09 Explain results | CAR-09 Transparency | RF-12,RNF-12 | CU-04,CU-12 | ESC-CU04-03,ESC-CU12-01 | CP-CU12-01; not executed |
| NEC-10 Inform decisions | CAR-10 Reports | RF-16,RNF-17 | CU-17 | ESC-CU17-01 | CP-CU17-01; not executed |

## 2. F2/F3 realization

| Realizacion | Artefactos | Catalogo canonico |
|---|---|---|
| `ESC-CU04-01` consulta/priorizacion | F2 sequence/communication 01, F3 `process-cu04-01` | `ESC-CU04-01`; invokes subflow `ESC-CU04-03` detail and `ESC-CU04-04` review |
| `ESC-CU04-02` empty/explicit MEDIO | F2 sequence/communication 02, F3 `process-cu04-02` | `ESC-CU04-02`; does not redefine 03/04/05/06 |
| `ESC-CU03-01` scheduled run | F3 `process-cu03-01`, logical/deployment views | `ESC-CU03-01`; failure and publication policy evidence |

## 3. Architecture evidence additions

| Criterion | Architecture evidence | Evidence status |
|---|---|---|
| Layered and ports/adapters | `logical-view.puml`, `architecture-document.md` | Proposed |
| Source/model fallback policy | ADR-004, ADR-024, `process-cu03-01.puml`, QA-03 | Proposed |
| Alert transition audit | ADR-018, `process-cu04-01.puml`, `RevisionAlerta` model | Proposed/documentary evidence |
| MVP versus deferred deployment | ADR-005, `deployment-view.puml` | Proposed |
| Traceable publication precondition | `process-view.puml`, process details | Proposed |

## Rules

- Non-existent references block artifact approval.
- `Not executed` means test design exists without execution evidence; `designed`/`proposed`/`documentary evidence` must not be reported as execution.
- Architecture evidence does not convert this proposal into an approved baseline.
