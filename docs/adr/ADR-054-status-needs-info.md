# ADR-054 — Status `status:needs-info`

**Status:** Accepted for the tracker
**Date:** 2026-11-26
**Decision-maker:** Project owner

## Decision

`status:needs-info` will be a canonical status separate from `area:requirements`.
It will represent a work item awaiting clarification or information before it can
proceed.

The state machine will be:

```text
status:triage → status:needs-info → status:ready
status:triage → status:ready
status:ready → status:in-progress → status:review → status:done
```

`status:blocked` is cross-cutting and `status:out-of-scope` is terminal. The reason
for `needs-info` or `blocked` must be recorded in the Issue body.

## Consequences

- `area:requirements` retains its disciplinary meaning.
- Project filters can distinguish triage, waiting for information, and actual
  blocking.
- A work item does not move to `status:ready` without resolving the required information.
