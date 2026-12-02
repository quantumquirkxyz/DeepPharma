# ADR-029 — Mandatory human review

**Status:** Accepted for MVP
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Decision

DeepPharma will only generate inventory information, risk results, and alerts
for authorized human review. It will not automatically execute clinical actions,
institutional restocking, or irreversible operational changes based on an ML
result or the fallback.

Any subsequent action must retain the actor, authorization, result context, and
decision audit trail.

## Consequences

- The system provides operational support; it is not an autonomous decision-maker.
- Alerts must show context and limitations.
- Tests must verify that a prediction does not independently mutate the inventory
  or trigger restocking.
