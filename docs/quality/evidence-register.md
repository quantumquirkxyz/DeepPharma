# Quality Evidence Register

**Status:** Initial; executed evidence partially archived; not all cases have
been executed.

| Evidence | Scope | Status | Source |
|---|---|---|---|
| API unit/integration smoke tests | tracer bullet API | Executed; PASS (12 passed) | `.reports/execution/20261126/api-pytest.txt` |
| Frontend lint | web application | Executed; PASS | `.reports/execution/20261126/web-lint.txt` |
| Frontend production build | web application | Executed; PASS | `.reports/execution/20261126/web-build.txt` |
| Alembic migrations in SQLite | isolated local schema | Executed; PASS on temporary database; existing local database fails because of prior state | `.reports/execution/20261126/alembic-upgrade-isolated.txt`, `.reports/execution/20261126/alembic-upgrade.txt` |
| Cases CP-CU01 through CP-CU19 | academic catalog | Designed, not executed | `docs/quality/test-catalog.md` |
| SUS tests | CU-06 | Not executed | `docs/requirements/use-cases/CU-06.md` |
| Load/concurrency | performance NFR | Not executed | `docs/architecture/quality-scenarios.md` |
| External security | security and privacy | Not executed | `docs/quality/test-plan.md` |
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
| Auditing | append-only events, integrity, and corrections through new events | Not executed | `docs/adr/ADR-030-auditoria-inmutable.md` |
| Audit access | role, scope, rejection, and query traceability | Not executed | `docs/adr/ADR-031-acceso-restringido-auditoria.md` |
| Data separation | restricted original, minimal projection, and exceptional access | Not executed | `docs/adr/ADR-032-dataset-original-restringido.md` |
| Restricted-data protection | encryption, access, auditing, and rotation without secrets in Git | Not executed | `docs/adr/ADR-033-proteccion-de-datasets-restringidos.md` |
| Data incident | containment, evidence, assessment, communication, and recovery | Not executed | `docs/adr/ADR-034-incidentes-de-datos.md` |
| Kill switch and rollback | permissions, deactivation, fallback, recovery, and auditing | Not executed | `docs/adr/ADR-035-kill-switch-y-rollback.md` |

## Rule

A designed case is not evidence of compliance. Each new piece of evidence must
record the date, environment, version, input, result, status, and reproducible
artifact.
