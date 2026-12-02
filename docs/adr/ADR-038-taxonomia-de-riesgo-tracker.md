# ADR-038 — Tracker Risk Taxonomy

**Status:** Accepted for the tracker workflow
**Date:** 2026-11-25
**Decision maker:** Project owner

## Decision

Work items may carry exactly one `risk:*` label:

- `risk:critical`;
- `risk:high`;
- `risk:medium`;
- `risk:low`;
- `risk:unknown`.

`risk:unknown` is used when sufficient assessment is not yet available.
Priority (`priority:*`) and risk (`risk:*`) are independent dimensions.

## Consequences

- Priority expresses urgency or precedence.
- Risk expresses impact or technical/operational uncertainty.
- The Project can filter both dimensions without conflating them.
- Every risk must also be explained in the Issue body.
