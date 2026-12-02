# Initial API Contracts

**Version:** 0.2
**Status:** Propuesta conceptual para planificación; boundary and OpenAPI details pending implementation
**Source:** use cases and architecture

## Principles

- Contracts represent domain resources and operations.
- Every operation requires authorization according to role and scope.
- Responses do not expose secrets or data outside the permitted scope.
- Errors have a consistent structure.
- Contracts are versioned before breaking consumers.
- `RevisionAlerta` is the canonical alert-transition resource name.

## Candidate Resources

All paths in this section are relative to the global `/api/v1` prefix required by
ADR-011. Thus `/datasets` is exposed as `/api/v1/datasets` in the MVP contract.
`/datasets` is the canonical dataset resource. `/historical-datasets` is only a
candidate compatibility alias and is not a current route or implementation claim.

| Resource | Related use cases |
|---|---|
| `/inventory` | CU-05, CU-13 |
| `/datasets` | CU-01, CU-07, CU-08 |
| `/experiments` | CU-02, CU-10 |
| `/models` | CU-11 |
| `/predictions` | CU-03, CU-12 |
| `/alerts`, `/alerts/{id}/revisions` (`/history` historical alias) | CU-04, CU-14, CU-15 |
| `/reports` | CU-17 |
| `/users` and `/roles` | CU-18 |
| `/integrations` | CU-09, CU-19 |

## Common Error Contract

```json
{
  "code": "VALIDATION_ERROR",
  "message": "Actionable description",
  "details": [],
  "traceId": "correlation-identifier"
}
```

## Rules

- `4xx` represents consumer or authorization errors; `5xx` represents service/dependency failures.
- Mutating operations define idempotency when applicable.
- Prediction responses include model, version, date, horizon, source, origin and limitations.
- Inventory responses include source, date and update status.
- Alert responses include originating prediction/condition and publication/vigencia.
- Revision writes include `estadoAnterior`, `estadoNuevo`, `actor`, `fecha` and `observacion`.

## Data Mapping

| Resource | Entities | Minimum security | Status |
|---|---|---|---|
| `/inventory` | `InventarioActual`, `RegistroInventario` | `inventory:read/write` + explicit center assignment | Implemented |
| `/datasets` | `ConjuntoDatos` | `inventory:write` + explicit center assignment | Implemented |
| `/predictions` | `PrediccionRiesgo` | `inventory:read` | Conceptual |
| `/alerts` | `AlertaDesabastecimiento`, `RevisionAlerta` | read/manage + explicit center assignment | Implemented |
| `/integrations` | external sources | administration | Not implemented |

`RevisionAlerta` is the only current API and data-model name; historical naming is
isolated in the [migration note](../architecture/notes/alerta-revision-migracion.md).
This document does not claim production approval.

## Runtime Notes

All routes are under `/api/v1`. Center access is deny-by-default through `usuarios_centros`; an empty assignment returns no data or 403 for mutations. `RevisionAlerta` is canonical, append-only and hash-linked, while `/history` and request field `comentario` remain documented historical aliases. Risk coverage follows ADR-057 and reports `INDETERMINADO` when consumption data is absent. Critical-condition notifications are persisted idempotently in `notificaciones_simuladas` after the alert transaction; no delivery is claimed. The MVP remains synchronous; scheduler/queue/worker extensions remain deferred by ADR-005.

Dataset application is transactional: `POST /datasets` and `POST /datasets/validate` validate every record, require every referenced center to belong to the authenticated user, persist the dataset, and apply valid rows to `InventarioActual` plus `RegistroInventario` in one database transaction. A rejected dataset is retained for validation traceability but never changes inventory. Authorization is all-or-nothing for mixed-center payloads; persistence errors roll back both dataset and inventory changes and return a safe `409` with the request `traceId`. Dataset inventory history uses `fuente=DATASET`, the authenticated actor, and the propagated/generated `traceId`.

## Decisions Pending Closure

OpenAPI publication, pagination, domain codes and institutional thresholds remain pending; runtime uses explicit provisional configuration and does not claim production approval.
