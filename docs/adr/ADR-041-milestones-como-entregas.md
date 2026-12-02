# ADR-041 — Milestones as Deliverables

**Status:** Accepted for the tracker
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Decision

Each Milestone represents an MVP deliverable with:

- stable name;
- objective;
- scope;
- optional date;
- closure criterion.

The Parent Spec, its Sub-Specs, and its Tickets will share the corresponding
Milestone. The Milestone groups the deliverable but does not replace the
Parent Spec → Sub-Spec → Ticket relationship.

Milestones will not be used to represent phases such as Spec, Implementation, or
Review; those phases belong to the tracker's statuses and labels.

## Consequences

- Milestone progress can be measured by its child Issues.
- A ticket must not belong to a different Milestone from its Parent Spec without
  an explicit decision.
- Creating or modifying Milestones requires separate remote approval.
