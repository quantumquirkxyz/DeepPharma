# ADR-021 — Institutional Data Governance

**Status:** Accepted
**Date:** 2026-11-25
**Decision maker:** Project owner

## Decision

No institutional data may enter the system without:

- documented authorization;
- classification;
- source and license or permission;
- data owner;
- purpose of use;
- retention policy;
- access controls;
- provenance record.

Until these conditions are met, synthetic fixtures or authorized public data
must be used.

When the complete source dataset must be retained, the separation defined in
`ADR-032` applies: restricted original and minimal operational projection.

## Consequences

- The absence of institutional data must not be concealed as a model failure.
- Synthetic datasets must remain identified.
- Subsequent incorporation requires a privacy and security review.
