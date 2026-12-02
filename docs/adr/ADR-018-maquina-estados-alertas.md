# ADR-018 - Alert State Machine

**Status:** Accepted for MVP
**Date:** 2026-11-25
**Decision maker:** Project owner

## States

```text
NUEVA -> RECONOCIDA -> EN_REVISION -> RESUELTA
  |                    |
  +--------------------+-> DESCARTADA
  +-> EN_REVISION
```

`DESCARTADA` can be reached from open states. `RESUELTA` and `DESCARTADA` are
terminal.

## Rules

- Every valid transition persists `estadoAnterior`, `estadoNuevo`, `actor`,
  `fecha`, and `observacion` through `RevisionAlerta`.
- Invalid transitions are rejected without mutating the alert.
- A terminal alert cannot be modified.
- Acknowledging is not equivalent to resolving.
- Consequences include explicit transition tests, visible actions for valid/invalid transitions, and reopening only through a documented non-terminal transition; no new canonical state is introduced.
- The UI must preserve visible previous/new state, actor, date, observation, and rejection/error feedback for every attempted transition.

Current architecture and API use `RevisionAlerta`; historical naming is isolated
in the [migration note](../architecture/notes/alerta-revision-migracion.md).
