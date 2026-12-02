# ADR-056 — Optional Mapping of Native Issue Types

**Status:** Accepted as a compatibility policy
**Date:** 2026-11-26
**Decision maker:** Project owner

## Decision

The `type:*` labels are mandatory and canonical. GitHub native Issue Types are
optional:

- use them only if they are available;
- require an exact, documented mapping;
- they must not contradict the label;
- a partial or ambiguous mapping blocks the dry-run;
- if they are unavailable, do not invent a substitute.

## Consequences

- The local taxonomy remains portable.
- `make-project` and publication must verify capabilities before mutating.
- The absence of native Issue Types does not block the label hierarchy.
