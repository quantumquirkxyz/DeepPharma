# ADR-046 — Explicit Dependencies Separate from Hierarchy

**Status:** Accepted for the tracker
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Decision

The Parent Spec → Sub-Spec → Ticket relationship expresses hierarchy and does
not imply blocking. Native `blocked_by` dependencies will be created only when
a genuine execution precondition exists.

The body of each work item will also retain:

- `Blocked by`;
- `Blocks`;
- an explanation of the precondition;
- the evidence required to release the block.

## Consequences

- The implementation DAG is not inferred artificially from the hierarchy.
- `to-tickets` must justify each blocking edge.
- The Project can display hierarchy and blocking as separate dimensions.
