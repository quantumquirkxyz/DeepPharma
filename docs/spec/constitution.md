# DeepPharma SDD Constitution

**Version:** 0.1
**Status:** Proposed baseline
**Date:** 2026-11-25

## 1. Scope

The executable MVP covers inventory, data validation and import, baseline
prediction, auditable alerts, RBAC, and a simulated SALMI adapter. Reproducible
ML training with synthetic or authorized public data is part of the MVP.
Unauthorized institutional data and real SALMI integration without an
authorized contract are out of scope.

## 2. Architectural Invariants

1. The domain does not depend on frameworks or external integrations.
2. Mutating operations leave auditable evidence.
3. External data passes validation before affecting inventory or risk.
4. The deterministic baseline is not presented as a validated ML model.
5. SALMI remains behind a port and a replaceable adapter.
6. Permissions are derived from the role and verified in the backend.
7. Migrations are reproducible and are not replaced by manual changes.

## 3. Required Quality

- Automated tests for each slice.
- Frontend lint and typecheck/build.
- `git diff --check`.
- Metrics, institutional data, and model results are not fabricated.
- Secrets are not stored in the repository.
- User interfaces must preserve loading, error, and empty states.

## 4. Traceability

Each change must link a requirement, use case, task, code, test, and evidence.
Divergences among the spec, plan, tasks, and implementation block slice
completion.

## 5. Data and Privacy

Development uses synthetic, public, or authorized data. Provenance, version,
and validation status are retained. Secrets are supplied through environment
variables or an external manager.

## 6. Definition of Done

A slice is complete when:

- it meets its acceptance criteria;
- it has automated tests;
- it updates documentation and traceability;
- it passes the quality gates;
- it declares residual risks or pending items.
