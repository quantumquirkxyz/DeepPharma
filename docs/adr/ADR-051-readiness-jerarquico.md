# ADR-051 — Hierarchical Readiness

**Status:** Accepted for the tracker workflow
**Date:** 2026-11-25
**Decision-maker:** Project Owner

## Decision

- Parent Spec starts in `status:triage` and moves to `status:ready` only after
  approval.
- Sub-Spec cannot move to `status:ready` before its Parent Spec.
- A Ticket can move to `status:ready` only when it has concrete criteria, an
  explicit seam, tests, evidence, and resolved blockers.

The readiness hierarchy does not replace native dependencies; both must be
consistent.

## Consequences

- `implement` receives only ready and traceable Tickets.
- The Project can show the actual boundary of executable work.
- A blocked Issue remains in `status:blocked`, even when its parent is ready.
