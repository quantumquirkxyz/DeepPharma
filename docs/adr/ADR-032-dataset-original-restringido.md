# ADR-032 — Restricted Original and Minimal Operational Projection

**Status:** Accepted for MVP
**Date:** 2026-11-25
**Decision maker:** Project owner

## Decision

When a complete source dataset must be retained for reproducibility, it will
be stored in a restricted, versioned repository with separate access controls.
The operational application will use a minimal projection containing the
fields required for inventory, risk, audit, and evaluation.

Operational users will not have automatic access to the complete original.
Any exceptional extraction or query requires authorization, a stated purpose,
logging, and compliance with the applicable data policy.

## Consequences

- Reproducibility is preserved without exposing unnecessary data.
- The original's hash and reference must be linked to the experiment.
- Retention and deletion of the original remain subject to institutional
  policy.
