# Initial API Contracts

**Version:** 0.1
**Status:** Accepted technical baseline; boundary and OpenAPI details pending implementation
**Source:** use cases and architecture

## Principles

- Contracts represent domain resources and operations.
- Every operation requires authorization according to role and scope.
- Responses do not expose secrets or data outside the permitted scope.
- Errors have a consistent structure.
- Contracts are versioned before breaking consumers.

## Candidate Resources

| Resource | Related use cases |
|---|---|
| `/inventory` | CU-05, CU-13 |
| `/historical-datasets` | CU-01, CU-07, CU-08 |
| `/experiments` | CU-02, CU-10 |
| `/models` | CU-11 |
| `/predictions` | CU-03, CU-12 |
| `/alerts` | CU-04, CU-14, CU-15 |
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

- `4xx` represents consumer or authorization errors.
- `5xx` represents service or dependency failures.
- Mutating operations must define idempotency when applicable.
- Prediction responses must include model, version, date, and horizon.
- Inventory responses must include source, date, and update status.
- Alert responses must include the originating prediction or condition.

## Decisions Pending Closure

- OpenAPI as the published and versioned contract.
- Pagination, filters, and maximum collection limits.
- Domain codes and error catalog.
- Idempotency for mutating operations.
- Health-center scope for each query.
- Compatibility and deprecation policy.

## Pending Work

- Implement the versioned OpenAPI specification.
- Implement pagination and filters.
- Implement domain codes.
- Implement idempotency keys.

## Data Mapping

| Resource | Entities | Minimum security | Status |
|---|---|---|---|
| `/inventory` | `InventarioActual`, `RegistroInventario` | `inventory:read/write` + scope | Partial |
| `/datasets` | `ConjuntoDatos` | `inventory:write` | Initial validation |
| `/predictions` | `PrediccionRiesgo` | `inventory:read` | Baseline |
| `/alerts` | `AlertaDesabastecimiento`, `GestionAlerta` | read/manage + scope | Partial baseline |
| `/integrations` | external sources | administration | Not implemented |

The `Partial` status means that a tracer bullet exists; it does not mean that
the contract is approved for production.
