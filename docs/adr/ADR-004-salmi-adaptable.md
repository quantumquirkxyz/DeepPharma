# ADR-004 - SALMI Behind a Replaceable Adapter

**Status:** Accepted
**Date:** 2026-11-25
**Decision:** DeepPharma Team

## Context

There is not yet an authorized technical contract for connecting SALMI. Coupling
the domain to a hypothetical API would create false integration and data risk.

## Decision

The MVP defines an `ExternalInventorySource`/`PuertoInventarioExterno` port and
uses a simulated adapter with synthetic fixtures. Source errors are logged; the
last valid result is retained and marked `DESACTUALIZADO`. Inventory is never
silently modified. A new result is published only after successful persistence.

## Failure policy

When the source is unavailable, an explicitly approved/configured deterministic
fallback may run and must identify origin, version, cause and `traceId`. Without
that fallback, the run is blocked/failed and no new result is published. This
policy is shared by `ESC-CU03-01`, ADR-024, QA-03 and the quality catalogue.

## Consequences

- The domain can be tested without SALMI.
- The real contract can replace the adapter without redesigning the domain.
- The real integration remains blocked until authorization and a verifiable
  contract are received.
