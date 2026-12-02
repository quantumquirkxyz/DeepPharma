# ADR-037 — Aligned States Between Issues and Project

**Status:** Superseded by ADR-054
**Date:** 2026-11-25
**Decision maker:** Project owner

## Decision

Issues will use the following state machine:

```text
status:triage → status:ready → status:in-progress → status:review → status:done
                         └──→ status:blocked
```

`status:out-of-scope` represents a terminal exit. The native `Status` field
of the GitHub Project will reflect these states, and no parallel phase that
could diverge will be created.

> This version is superseded by `ADR-054`, which adds
> `status:needs-info` between triage and ready.

## Consequences

- The Issue label is the tracker's canonical semantic marker.
- The Project serves as an operational and visual projection.
- State changes must remain consistent between Issue and Project.
- Exact native states will be mapped during the `make-project` dry run.
