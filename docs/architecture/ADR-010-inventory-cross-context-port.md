# ADR-010: Inventory cross-context application port

- **Status:** Accepted
- **Date:** 2026-12-27
- **Decision owner:** Project maintainer

## Context

The inventory API use case `create_inventory()` is designed for an HTTP request:
it handles authorization, request idempotency, manual source attribution, and
the API response shape. Dataset ingestion and risk/alert evaluation are
different application consumers.

Dataset ingestion must update inventory and append `RegistroInventario` inside
the same transaction as dataset persistence. It must also supply
`fuente="DATASET"` rather than inherit an API-specific `"MANUAL"` default.
Risk and alert evaluation needs scoped inventory data and stable identifiers
without importing the inventory ORM entity.

## Decision

Define `InventoryWritePort` and `InventoryReadPort` in the inventory domain.
The write port accepts an external session, performs versioned upsert plus
append-only history, and never commits. The read port returns stable
`InventoryReadModel` DTOs and explicit join-supporting identifiers. The
SQLAlchemy repository implements these ports.

## Consequences

- Dataset ingestion can share the caller's transaction and preserve history
  semantics.
- Risk and alerts can consume stable data without depending on SQLAlchemy
  internals.
- `create_inventory()` remains API-oriented and is not overloaded with
  cross-context responsibilities.
- Tickets #118 and #119 must migrate to the port rather than reproduce direct
  ORM queries.
- The port may evolve after real consumer migrations, but changes must preserve
  transaction ownership, version checks, and append-only history.
- The distinct expected-version error added during #118 is an additive
  `#123 interface addition` required to preserve the dataset API's 422 versus
  409 behavior.
