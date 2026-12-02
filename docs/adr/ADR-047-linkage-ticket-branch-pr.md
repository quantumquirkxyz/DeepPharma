# ADR-047 — Ticket → branch → PR traceability

**Status:** Accepted for the delivery workflow
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Decision

Each Ticket may have at most one linked implementation PR. The branch
will follow the convention:

```text
issue/<number>-<slug>
```

The PR will copy the Ticket's labels and Milestone. `Closes #N` will be used
only when automatic closure is desired and compatible with the verification
workflow and `ship-subissue`.

## Consequences

- A PR must not conceal changes from multiple Tickets without justification.
- The branch does not replace the Issue–PR link.
- Publishing the PR remains a separate responsibility from
  `implement`.
