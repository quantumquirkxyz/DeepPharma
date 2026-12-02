# ADR-055 — Synchronized Ticket–PR Cycle

**Status:** Accepted for the delivery workflow
**Date:** 2026-11-26
**Decision maker:** Project owner

## Decision

| Event | Ticket | PR | Project |
|---|---|---|---|
| PR opened | `status:review` | `status:review` | `Review` |
| Changes requested | `status:review` | `status:review` | `Review` |
| Merge and criteria verified | `status:done` | `status:done` | `Done` |
| PR closed without merge | `status:in-progress` or `status:blocked` | closed state | corresponding projection |

The PR copies the Ticket labels. Final closure requires verification of
criteria and evidence; the merge alone does not replace verification.

## Consequences

- Ticket, PR, and Project maintain a single delivery narrative.
- Automation must be idempotent and detect divergences.
- A PR closed without merge does not automatically complete the Ticket.
