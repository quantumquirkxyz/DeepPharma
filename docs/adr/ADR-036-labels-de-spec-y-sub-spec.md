# ADR-036 — Explicit Labels for Specs and Sub-Specs

**Status:** Accepted for the tracker workflow
**Date:** 2026-11-25
**Decision maker:** Project owner

## Decision

DeepPharma extends the canonical `type:*` family with:

- `type:spec` for Parent Specs;
- `type:sub-spec` for Sub-Specs.

Both use `area:requirements` and a single `status:*` label. `type:documentation`
is reserved for documentation that is not a specification.

`type:documentation` will not be assigned together with `type:spec` or
`type:sub-spec`, because each work item must have one primary type.

## Consequences

- The Issue hierarchy is visible without relying solely on the native
  sub-issue relationship.
- `to-spec` must use DeepPharma's local taxonomy even though its generic
  value mentions `type:documentation`.
- Remote label creation requires a separate approved operation.
- Differences from generic defaults are consolidated in
  `docs/reference/agents/skill-contract-overrides.md`.
