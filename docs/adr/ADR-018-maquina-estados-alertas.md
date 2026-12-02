# ADR-018 — Alert State Machine

**Status:** Accepted for MVP
**Date:** 2026-11-25
**Decision maker:** Project owner

## States

```text
NUEVA → RECONOCIDA → EN_REVISION → RESUELTA
  └──────────────→ DESCARTADA
  └────→ EN_REVISION
```

`DESCARTADA` can be reached from open states. `RESUELTA` and
`DESCARTADA` are terminal.

## Rules

- Every valid transition preserves the actor, date, comment, and states.
- Invalid transitions are rejected without mutating the alert.
- A terminal alert cannot be modified.
- Acknowledging is not equivalent to resolving.

## Consequences

- Transition tests use tables and state coverage.
- The frontend must display actions according to the state.
- Reopened alerts require an explicit subsequent decision.
