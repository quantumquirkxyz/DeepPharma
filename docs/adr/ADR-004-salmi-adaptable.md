# ADR-004 — SALMI Behind a Replaceable Adapter

**Status:** Accepted
**Date:** 2026-11-25
**Decision:** DeepPharma Team

## Context

There is not yet an authorized technical contract for connecting SALMI. Coupling
the domain to a hypothetical API would create a false integration and data risk.

## Decision

The MVP defines an `ExternalInventorySource` port and uses a simulated adapter
with synthetic fixtures. Source errors are logged and do not silently modify
inventory.

## Consequences

- The domain can be tested without SALMI.
- The real contract can replace the adapter without redesigning the domain.
- The real integration remains blocked until authorization and a verifiable
  contract are received.
