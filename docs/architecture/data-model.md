# Data model

- Status: Current informative architecture
- Date: 2026-12-10
- Owner: Project maintainer
- Scope: Logical entities and integrity boundaries represented by the API
- Verification: SQLAlchemy model tests, Alembic migration tests, and API contract tests

## Core entities

| Entity | Responsibility | Key integrity boundary |
|---|---|---|
| `Usuario` | Identity, role, active state, and assigned centers | Access is deny-by-default and scoped by assigned center. |
| `CentroSalud` | Operational scope | User scope bindings define the readable and mutable scope. |
| `Medicamento` | Medicine catalog | Inventory identifies a medicine and center pair. |
| `InventarioActual` | Current stock | One row per medicine/center; updates use an expected version. |
| `RegistroInventario` | Append-only stock history | Records actor, source, trace, version, and integrity hash. |
| `ConjuntoDatos` | Imported dataset version | Stores source, version, validation state, errors, limits, and trace. |
| `PrediccionRiesgo` | Operational risk result | Stores level, horizon, model version, origin, limitations, and trace. |
| `AlertaDesabastecimiento` | Alert condition and lifecycle | Links inventory and prediction; state changes are audited. |
| `RevisionAlerta` | Alert transition record | Stores actor, prior/new state, comment, timestamp, and chain integrity. |
| `ApiIdempotency` | HTTP mutation replay boundary | Binds a key to payload identity, user, operation, and resources. |
| `jobs` / `job_effects` | Local execution and effect identity | A scoped job key commits at most one durable effect. |

## Data flow

1. An authorized caller imports or updates inventory data.
2. Validation preserves source, version, and validation outcome before any
   inventory mutation.
3. The risk workflow reads authorized inventory and applies the deterministic
   baseline rule, recording provenance and limitations.
4. A risk result may create or update an alert. Alert transitions append a
   `RevisionAlerta` record and do not erase history.
5. Local job execution stores identity and digests rather than exposing payload
   values in its public view. Simulated notifications are idempotent and do not
   deliver to an external provider.

## Invariants

- Only synthetic, public, or explicitly authorized data is accepted for local
  workflows; fixtures declare their source.
- Out-of-scope rows are not returned to an authorized user, and unauthorized
  access does not reveal data.
- Invalid input and stale inventory versions fail without silently mutating the
  current inventory.
- Append-only histories are ordered and hash-linked. PostgreSQL trigger
  definitions exist as a migration; PostgreSQL execution evidence is not implied
  by local SQLite tests.
- Idempotency keys reject a different payload, user, scope, or operation rather
  than replaying a different effect.
- A failed or unavailable source/model does not silently replace inventory with
  an unverified result.

The physical schema is implementation-owned by `apps/api/app/models.py` and
Alembic migrations. This document does not introduce a separate physical-schema
proposal.
