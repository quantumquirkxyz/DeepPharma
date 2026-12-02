# ADR-045 — Labels-by-level contract

**Status:** Accepted for the tracker
**Date:** 2026-11-25
**Decision maker:** Project owner

## Decision

The minimum metadata per level will be:

| Level | Required labels |
|---|---|
| Parent Spec | `type:spec`, `area:requirements`, `status:*`, `priority:*`, `risk:*` |
| Sub-Spec | `type:sub-spec`, `area:requirements`, `status:*`, `priority:*`, `risk:*` |
| Ticket | Specific `type:*`, `area:requirements`, `status:*`, `priority:*`, `risk:*` |
| PR | Labels from the linked Ticket; review status updated when applicable |

The body of each Issue retains requirements, scope, dependencies, criteria,
validation, evidence, and documentary references. Labels do not replace
traceable content.

## Consequences

- The taxonomy can be validated automatically before publication.
- A Ticket without `risk:*` or `priority:*` is not ready for publication.
- A PR cannot become a metadata source independent of the Ticket.
