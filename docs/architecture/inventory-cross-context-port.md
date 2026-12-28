# Inventory cross-context port

**Status:** Accepted for Ticket #123 planning and implementation
**Date:** 2026-12-27
**Scope:** Dataset ingestion and risk/alert consumers
**Implementation:** `app/domain/inventory/ports.py` and
`app/infrastructure/inventory/repository.py`

## Contract

The inventory domain exposes a `Protocol` with two consumer-facing shapes:

- `InventoryWritePort.upsert_with_history(...)` accepts a caller-owned session,
  performs an upsert with optimistic version checking, and appends a history
  row using the caller-supplied `fuente`. It distinguishes a missing expected
  version from a stale expected version so consumers can preserve their
  endpoint-specific error contracts.
- `InventoryReadPort.scoped_inventory(...)` returns stable
  `InventoryReadModel` DTOs for authorized centers.
- `InventoryReadPort.inventory_join_keys(...)` returns the same stable
  identifiers and fields for predictions/alerts joins without exposing the
  `InventarioActual` ORM entity.

The SQLAlchemy adapter flushes changes but never commits or opens a transaction.
The consuming application use case retains transaction ownership.

## Consumer boundaries

`datasets.py` uses the write port for `DATASET` ingestion. The risk router
delegates evaluation to `app/application/risk/use_cases.py`, which consumes
`InventoryReadModel` DTOs supplied by the read port; the router uses the same
read and join-key contract for predictions and alerts. Risk queries remain
queries over risk-owned entities; the inventory port supplies only authorized
stable IDs and fields.

Risk layering is explicit: pure coverage and stock-classification policies live
under `app/domain/risk/`, while persistence and `INDETERMINADO` mapping remain
in the risk application use case. The `baseline-rules-1` deterministic fallback
is unchanged and remains isolated from the inventory adapter.

## Evidence

`tests/test_inventory_port.py` verifies structural port conformance, caller
supplied `DATASET` history, version conflicts, session reuse, scoped DTOs, and
join-capable identifiers.
