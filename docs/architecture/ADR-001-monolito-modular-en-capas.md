# ADR-001 — Layered modular monolith (compatibility view)

> The canonical version is in
> [`../adr/ADR-001-monolito-modular-en-capas.md`](../adr/ADR-001-monolito-modular-en-capas.md).
> `docs/adr/` is the sole authoritative location for ADRs. This compatibility
> view is retained to preserve existing links; its historical text below is
> non-normative and must not be edited as a second decision record.

**Status:** Compatibility view (non-canonical)
**Date:** 2026-11-25
**Decision-maker:** DeepPharma team

## Context

DeepPharma needs to integrate inventory, historical data, prediction, alerts, dashboard, and academic evaluation. The team must demonstrate traceability, testing, and a reproducible architecture with limited resources.

## Decision

Use a **layered modular monolith** for the first MVP:

- presentation;
- application;
- domain;
- infrastructure;
- data and ML module through internal contracts;
- adapters for SALMI and external sources.

The database will be PostgreSQL once the implementation stack is confirmed. Training and inference will be separated through interfaces and versioned artifacts.

## Initially rejected alternatives

- **Microservices:** unnecessary operational and deployment complexity for the first MVP.
- **Serverless:** introduces platform and observability decisions outside the initial academic scope.
- **Database logic:** increases coupling and makes testing harder.

## Consequences

### Positive

- Lower deployment complexity.
- Direct traceability between use cases and modules.
- Simpler integration tests.
- Ability to separate modules later.

### Negative

- The ML process may compete with the API for resources.
- Modular discipline is required to avoid a coupled monolith.
- Independent scalability is initially limited.

## Risks and review

Review this decision if volume, latency, training isolation, or SALMI integration requires separating components.
