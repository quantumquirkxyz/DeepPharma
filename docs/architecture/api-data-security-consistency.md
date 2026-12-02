# API–Data–Security Consistency Review

**Status:** Review completed; gaps recorded.

## Invariants

| Invariant | API | Data | Security | Status |
|---|---|---|---|---|
| One inventory record per medicine-center | POST updates | unique constraint | protected write | Partial: scope missing |
| Immutable history | history endpoint | append-only record | authenticated actor | Partial |
| Unvalidated dataset does not affect inventory | separate validation | dataset status | protected write | Application endpoint missing |
| Alert has an origin | alerts reference prediction | FK to prediction/inventory | protected read | Partial |
| Auditable alert action | PATCH | `GestionAlerta` | `alerts:manage` | Implemented for baseline |
| Isolated external source | proposed contract | source/version pending | authorized contract | Simulated SALMI pending |

The current implementation allows valid target statuses, but it still must
apply the `ADR-018` transition machine; this difference is recorded as an
implementation gap, not as full compliance.

The current catalog endpoints still require explicit protection to comply with
`ADR-020`; the documentation defines the target behavior and does not declare
the current code compliant.

## Contracts to close

- strict import-row schema;
- schema version;
- error responses;
- pagination and limits;
- center scope;
- idempotency;
- retention and audit querying.
