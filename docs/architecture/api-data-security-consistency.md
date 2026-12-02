# API-Data-Security Consistency Review

**Status:** Propuesta conceptual para planificación; gaps recorded, no production compliance claimed.

## Route prefix and dataset naming

The public MVP route prefix is `/api/v1` (ADR-011). Resource paths below are
relative to that prefix; for example, the canonical dataset route is
`/api/v1/datasets`. `/historical-datasets` is a non-vigente alias candidate only,
pending an explicit compatibility decision, and must not be documented as an
active endpoint.

## Invariants

| Invariant | API | Data | Security | Status |
|---|---|---|---|---|
| One inventory record per medicine-center | POST updates | unique constraint | protected write + center scope | Proposed |
| Immutable history | history endpoint | append-only `RegistroInventario` | authenticated actor | Proposed |
| Unvalidated dataset does not affect inventory | validation endpoint | dataset status | protected write | Gap to implement |
| Alert has an origin | alerts reference prediction/condition | provenance fields | protected read | Proposed |
| Auditable alert transition | PATCH | `RevisionAlerta` | `alerts:manage` + scope | Implemented; append-only hash integrity |
| Isolated external source | integration port | source/version | authorized contract | Simulated SALMI pending |

## Consistency rules

- `RevisionAlerta` is canonical; historical naming is isolated in the [migration note](notes/alerta-revision-migracion.md).
- ADR-018 validates every transition. Valid transitions persist previous/new state,
  actor, date and observation; invalid transitions reject without mutation.
- Authorization is role plus explicit `CentroSalud` scope; deny by default.
- Source/model failure retains the last valid result, marks it `DESACTUALIZADO`,
  and never silently modifies inventory.
- Fallback is usable only when approved/configured and is always identified as
  `FALLBACK_DETERMINISTA`; otherwise the run is blocked/failed and no new result
  is published.

## Contracts to close

- strict import-row schema and schema version; `/datasets` is canonical with GET/POST; `/historical-datasets` remains a historical alias candidate pending compatibility decision;
- error responses, pagination and limits;
- center scope and idempotency;
- retention and audit querying;
- approved model and source contracts.
