# ADR-044 — MVP Milestones

**Status:** Accepted for tracker preparation
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Decision

The MVP will be organized into five Milestones:

1. `M0 — Baseline and governance`;
2. `M1 — Data and inventory`;
3. `M2 — ML risk and fallback`;
4. `M3 — Alerts, audit, and notifications`;
5. `M4 — Security, operations, and verification`.

Each Milestone will have exactly one Parent Spec, its Sub-Specs, and its related
Tickets. Remote creation remains pending completion of `grill-with-docs`, review
of `automatic-refinement`, and approval of the baseline.

## Consequences

- The work has vertical, traceable deliverables.
- M0 may contain documentation and governance work without being confused with
  implementation.
- Dependencies between Milestones must be explicit and must not be assumed
  solely from the numerical order.
