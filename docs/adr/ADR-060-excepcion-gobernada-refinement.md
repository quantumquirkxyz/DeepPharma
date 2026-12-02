# ADR-060 — Governed Exception for automatic-refinement

**Status:** Accepted as a temporary exception
**Date:** 2026-11-26
**Decision-maker:** Project owner

## Context

The host does not provide isolated leasing or sufficient typed handoffs to
emit the automatic `RefinementArtifact` in the
`refined-awaiting-review` state. The skill must remain `blocked` and may not
simulate a successful execution.

There are two independent read-only reviews of the final fixed point. Both
confirm that the artifacts are coherent for planning, but keep the partial/not
executed criteria and benchmark limits explicit.

## Decision

A manual, temporary exception is accepted:

1. `automatic-refinement` retains the `blocked` status; it is neither renamed nor
   presented as having executed successfully.
2. The two independent reviews and their results are used as a manual planning
   gate.
3. Proceeding with `work-item-router`, `make-project`, Milestones, and
   Parent Specs is permitted.
4. Each Sub-Spec and Ticket must retain requirements, criteria, expected
   evidence, and risks; implementation from `not-executed` criteria is not
   permitted without a Ticket with `status:ready`.
5. The exception does not authorize claims of production compliance and does
   not replace testing, security, ML, auditing, or operational verification.
6. The exception expires when the host provides the required runtime or when
   the MVP is closed, whichever comes first.

## Consequences

- The workflow remains traceable and reversible without misrepresenting the
  automatic status.
- Remote publication can begin with the Project and the Specs hierarchy.
- `to-tickets` must record this ADR as an upstream exception and keep tickets
  without a verifiable handoff blocked.
- Every implementation remains required to pass testing and review.
