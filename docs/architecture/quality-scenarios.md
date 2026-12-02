# Architectural Quality Scenarios

**Version:** 0.2
**Status:** Propuesta conceptual para planificación; objetivos pendientes de aprobación y medición
**Source:** non-functional requirements, `SRC-11`, `SRC-12`, `SRC-14`

| ID | Attribute | RNF relacionado | Stimulus source | Stimulus | Environment | Response | Expected evidence | Measurement status |
|---|---|---|---|---|---|---|---|---|
| QA-01 | Performance | RNF-01 | Administrator | Loads standard dataset | Documented local environment | Records and validates dataset | run log, validation timestamps | Pendiente |
| QA-02 | Performance | RNF-03, RNF-12 | Scheduler/API | Starts inference | MVP synchronous or conceptual worker | Results have run state and provenance | corrida, state transition, result records | Pendiente |
| QA-03 | Availability/integrity | RNF-09, RNF-12, RNF-14 | External source | SALMI unavailable | Active synchronization with fixture | Retain last valid result, mark `DESACTUALIZADO`, record failure; approved fallback only when configured; never silent inventory change | source error, old-result flag, fallback approval/origin, unchanged inventory | Diseñado; no medido |
| QA-04 | Security | RNF-18, RNF-19 | User | Requests outside scope | Operational system | Deny without revealing data | authorization/audit event | Pendiente |
| QA-05 | Auditability | RNF-18 | Administrator | Changes role/integration | Active configuration | Record actor/date/change | immutable audit record | Pendiente |
| QA-06 | Reproducibility | RNF-12 | ML engineer | Repeats experiment | Same dataset/configuration | Comparable result | config, seed, model/version digest | Pendiente |
| QA-07 | Modifiability | RNF-09, RNF-14 | Team | Replaces SALMI adapter or model adapter | Stable domain and ports | Domain unchanged; model storage uses `PuertoAlmacenamientoModelos` | contract tests, adapter substitution report | Diseñado; no medido |
| QA-08 | Integrity | RNF-05 | Pharmacist | Records invalid quantity | Active form | Reject without altering inventory | validation response and unchanged row | Pendiente |
| QA-09 | Traceability | RNF-12, RNF-14 | Auditor | Queries alert | Historical data available | Identify model/prediction/source/publication | lineage chain and traceId | Pendiente |
| QA-10 | Usability | RNF-06 | Pharmacist | Queries critical alerts | Prototype or MVP | Finds and understands information | task protocol/SUS | Pendiente |
| QA-11 | Observability | RNF-12, RNF-14 | Operator | Source/model/persistence/notification error | Conceptual process or MVP | Correlate and diagnose without false delivery claim | traceId, error log, runbook, notification attempt | Diseñado; no medido |
| QA-12 | Security | RNF-18, RNF-19 | Auditor | Out-of-scope access attempt | Operational system | Deny and audit with no leakage | correlated security event | Pendiente |

## Unified source/model policy

QA-03 and QA-07 use the same policy as ADR-004, ADR-024, `ESC-CU03-01` and the
catalogue: last valid result is retained and marked `DESACTUALIZADO`; inventory
is never silently modified. Approved/configured fallback is identified as
`FALLBACK_DETERMINISTA`. Without it, the run is blocked/failed and no new result
is published. Persistence failure has the same no-publication rule.

## Rules

- Every scenario derives from one or more `RNF-*`.
- Environment and expected evidence must be named before measurement.
- Objectives not yet measured are not presented as achieved.
- This table guides architecture and testing; it is not execution evidence.
