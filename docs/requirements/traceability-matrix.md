# Traceability matrix

**Version:** 0.6
**Status:** Final local validation reconciled 2026-12-05; row-level ledger validated, while organization-provided and production controls remain pending

The canonical row-level ledger is
[`requirements-traceability.json`](requirements-traceability.json). It is validated
by `npm run traceability:requirements`; the ledger digest and validator output are
recorded in the implementation artifact for issue #61. This matrix remains the
human-readable view.

## 0. Implemented repository slices

| Contract area                                 | Code/endpoint                                                                                                                                                                                                          | CU/scenarios                                                    | Evidence and boundary                                                                                                                                                                                                                                                                                                                                                                                                                                                                           |
| --------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- | --------------------------------------------------------------- | ----------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| Dataset loading, validation and preprocessing | `apps/api/app/data_pipeline.py`                                                                                                                                                                                        | CU-01, CU-07, CU-08                                             | Module tests pass within the current API suite; primitives only, not complete organization-provided ingestion                                                                                                                                                                                                                                                                                                                                                                                   |
| Inventory and audit                           | `apps/api/app/inventory.py`, `apps/api/app/risk.py`                                                                                                                                                                    | CU-05, CU-13; selected `ESC-CU04` audit paths                   | **195 API tests pass** in clean isolated SQLite with **92% total coverage**; local validation evidence is recorded without production assurance                                                                                                                                                                                                                                                                                                                                                 |
| Risk run and dashboard                        | `POST /api/v1/risk/runs`, `GET /api/v1/alerts/dashboard`                                                                                                                                                               | CU-03, CU-04; manual/indeterminate and critical/empty scenarios | 2 focused tests pass plus API regression tests; remaining baseline scenarios pending                                                                                                                                                                                                                                                                                                                                                                                                            |
| External integration seam                     | `apps/api/app/integrations.py`                                                                                                                                                                                         | CU-09, CU-19                                                    | 4 module tests pass with a simulated adapter; no real source contract verified                                                                                                                                                                                                                                                                                                                                                                                                                  |
| Reports and exports                           | Not implemented in the current API tree                                                                                                                                                                                | CU-17                                                           | Future scope; no reports/export module or endpoint is present and no acceptance test is claimed                                                                                                                                                                                                                                                                                                                                                                                                 |
| Reproducible ML pipeline                      | `apps/api/app/ml_pipeline.py`                                                                                                                                                                                          | CU-02, CU-10, CU-11                                             | **Implemented and module-tested**: temporal split, seed/configuration/dataset/artifact digests, metrics, baseline and operational explanation; no organization-provided or clinical validity claim                                                                                                                                                                                                                                                                                              |
| Model registry and drift                      | `apps/api/app/model_registry.py`, `apps/api/app/drift_monitoring.py`, migrations `018_model_registry` and `019_drift_observations`, `apps/api/tests/test_model_registry.py`, `apps/api/tests/test_drift_monitoring.py` | RF-02, RF-10, RF-11, RNF-14                                     | **Implemented and tested locally**: approval-gated lifecycle with baseline-comparison and temporal-validation evidence required before approval, hash-linked append-only events, kill switch, persisted drift observations, explicit non-claims of availability, clinical validity and organization-provided performance, and an explicit `alert_state` that records a degradation-alert handoff as pending until an alert is linked; no external registry, alert routing or production monitor |
| Worker queue                                  | `apps/api/app/job_queue.py`                                                                                                                                                                                            | RF-02, RNF-14                                                   | **Implemented and tested locally**: durable SQLite queue, leases, retries, idempotency and cancellation; production broker/store and worker operations pending                                                                                                                                                                                                                                                                                                                                  |
| Observability/readiness                       | `apps/api/app/observability.py`, `GET /ready`                                                                                                                                                                          | RNF-10, RNF-14                                                  | **Implemented and tested locally**: redacted structured logs, trace/correlation headers, in-process metrics and database readiness; collector, dashboards, SLOs and on-call ownership pending                                                                                                                                                                                                                                                                                                   |
| Web presentation baseline                     | `apps/web/app/page.tsx`, `apps/web/app/InventoryPanel.tsx`, `apps/web/app/OperationalCharts.tsx`                                                                                                                       | CU-05, selected CU-04 scenarios                                 | **Implemented and verified** with 5 Bun unit tests, lint, typecheck and production build; full dataset, reports, alerts and administrative web routes are not implemented                                                                                                                                                                                                                                                                                                                       |

## 0.1 Proposed promotion design

Promotion requirements remain designed and unexecuted in issue #59. The baseline
records them as future scope; no API, UI, migration, or test implementation is
claimed by this slice.

## 1. Requirements traceability

The current local validation records **195 API tests** with **92% total
coverage**, and **5 frontend unit tests**. “Implemented” below means repository
behavior covered by local checks; it does not mean organization-provided
approval, production deployment, clinical validation or an external security
assessment.

| Need                                | Feature                     | Requirement                                         | Use case                | Scenario                | Designed test/evidence                                       |
| ----------------------------------- | --------------------------- | --------------------------------------------------- | ----------------------- | ----------------------- | ------------------------------------------------------------ |
| NEC-01 Anticipate shortages         | CAR-01 Risk prediction      | RF-03,RNF-03,RNF-12,RNF-14                          | CU-03                   | ESC-CU03-01..05         | CP-CU03-01; not executed                                     |
| NEC-02 Know current inventory       | CAR-02 Inventory management | RF-05,RNF-05                                        | CU-05,CU-13             | ESC-CU05-01             | CP-CU05-01; not executed                                     |
| NEC-03 Use reliable historical data | CAR-03 Data quality         | RF-01,RF-07,RF-08                                   | CU-01,CU-07,CU-08       | ESC-CU01-01,ESC-CU07-01 | CP-CU01-01,CP-CU07-01; not executed                          |
| NEC-04 Evaluate models              | CAR-04 ML lifecycle         | RF-02,RF-10,RF-11                                   | CU-02,CU-10,CU-11       | ESC-CU02-01,ESC-CU10-01 | CP-CU02-01,CP-CU10-01; not executed                          |
| NEC-05 Act on risks                 | CAR-05 Actionable alerts    | RF-04,RF-12,RF-13,RF-14,RNF-12,RNF-14,RNF-15,RNF-18 | CU-04,CU-14,CU-15,CU-16 | ESC-CU04-01..06         | CP-CU04-01; designed/documentary evidence; execution pending |
| NEC-06 Validate usability           | CAR-06 Product evaluation   | RF-06,RNF-06                                        | CU-06                   | ESC-CU06-01             | CP-CU06-01; not executed                                     |
| NEC-07 Integrate sources            | CAR-07 Interoperability     | RF-09,RF-18,RNF-09                                  | CU-09,CU-19             | ESC-CU09-01             | CP-CU09-01; not executed                                     |
| NEC-08 Protect information          | CAR-08 Access and audit     | RF-17,RNF-18,RNF-19                                 | CU-18                   | ESC-CU18-01             | CP-CU18-01; designed/documentary evidence; execution pending |
| NEC-09 Explain results              | CAR-09 Transparency         | RF-12,RNF-12                                        | CU-04,CU-12             | ESC-CU04-03,ESC-CU12-01 | CP-CU12-01; not executed                                     |
| NEC-10 Inform decisions             | CAR-10 Reports              | RF-16,RNF-17                                        | CU-17                   | ESC-CU17-01             | CP-CU17-01; not executed                                     |

Every RF/RNF row in the ledger carries its source anchor, responsible owner,
actor, verifiable criterion, evidence plan, use case, scenario, test case, ADR
links, and current status. `pending` evidence means designed or documentary
coverage only; it is not an execution claim.

## 2. F2/F3 realization

| Realizacion                         | Artefactos                                         | Catalogo canonico                                                            |
| ----------------------------------- | -------------------------------------------------- | ---------------------------------------------------------------------------- |
| `ESC-CU04-01` consulta/priorizacion | F2 sequence/communication 01, F3 `process-cu04-01` | `ESC-CU04-01`; invokes subflow `ESC-CU04-03` detail and `ESC-CU04-04` review |
| `ESC-CU04-02` empty/explicit MEDIO  | F2 sequence/communication 02, F3 `process-cu04-02` | `ESC-CU04-02`; does not redefine 03/04/05/06                                 |
| `ESC-CU03-01` scheduled run         | F3 `process-cu03-01`, logical/deployment views     | `ESC-CU03-01`; failure and publication policy evidence                       |

### 2.1 Continuity-state reconciliation

| State/condition         | CU-03/CU-04 treatment                                                                                  | Evidence status                                                          |
| ----------------------- | ------------------------------------------------------------------------------------------------------ | ------------------------------------------------------------------------ |
| `INDETERMINADO`         | Missing denominator or insufficient data; never converted to `OK`, and displayed separately from `OK`. | Designed; focused implementation test exists, full case pending          |
| `DESACTUALIZADO`        | Retain the prior result with date, origin and limitation; do not present it as current.                | Designed/documentary; execution of `CP-CU03-05` and `CP-CU04-05` pending |
| `FALLBACK_DETERMINISTA` | Explicit, auditable route only when authorised; never represented as `MODELO_ML`.                      | Designed/documentary; `CP-CU03-04` pending                               |
| `ERROR`                 | Query or processing failure; do not reinterpret as empty or publish partial data as current.           | Designed; `CP-CU04-03` and `CP-CU04-06` failure paths pending            |
| `VACIO`                 | No permitted matches; retain editable filters and distinguish from query error.                        | Designed; focused empty-state test exists, case pending                  |
| Audit                   | Preserve actor, date, previous/new state, origin, version, data/cut and limitation fields.             | Documentary; broader audit acceptance pending                            |

## 3. Architecture evidence additions

| Criterion                          | Architecture evidence                                   | Evidence status               |
| ---------------------------------- | ------------------------------------------------------- | ----------------------------- |
| Layered and ports/adapters         | `logical-view.puml`, `architecture-document.md`         | Proposed                      |
| Source/model fallback policy       | ADR-003, ADR-002, `process-cu03-01.puml`, QA-03         | Proposed                      |
| Alert transition audit             | ADR-006, `process-cu04-01.puml`, `RevisionAlerta` model | Proposed/documentary evidence |
| MVP versus deferred deployment     | ADR-008, `deployment-view.puml`                         | Proposed                      |
| Traceable publication precondition | `process-view.puml`, process details                    | Proposed                      |

## Rules

- Non-existent references block artifact approval.
- `Not executed` means test design exists without execution evidence; `designed`/`proposed`/`documentary evidence` must not be reported as execution.
- Architecture evidence does not convert this proposal into an approved baseline.
