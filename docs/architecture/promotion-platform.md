# Model promotion boundary

- Status: Current informative architecture
- Date: 2026-12-10
- Owner: Project maintainer
- Scope: Model metadata and promotion-related evidence
- Verification: API model-registry tests and documentation checks

The current repository stores model metadata and drift observations as local
records. Risk evaluation uses the deterministic `baseline-rules-1` rule; no
external model registry or promotion service is part of the current runtime.

Any future model promotion workflow must preserve dataset provenance, evaluation
evidence, explicit approval, version identity, and rollback information. It must
also remain within the product boundary in `CONTEXT.md` and the data policy in
[ADR-003](../decisions/ADR-003-data-policy.md). This page is an architecture
boundary, not a claim that a promotion dashboard or external registry exists.
