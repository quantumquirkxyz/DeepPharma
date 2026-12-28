# Model promotion boundary

- Status: Current informative architecture
- Date: 2026-12-28
- Owner: Project maintainer
- Scope: Model metadata and promotion-related evidence
- Verification: API model-registry tests and documentation checks

The current repository stores model metadata and drift observations as local
records. Risk evaluation uses the deterministic `baseline-rules-1` rule. Ticket
#170 adds a **contract-only scaffold** for a future promotion workflow, but the
`PROMOTION_PLATFORM_ENABLED` feature flag is disabled by default and the
promotion router is not mounted in the default API.

When manually enabled in a test environment, the scaffold exposes only:

- promotion lifecycle states and declared transitions;
- trace and correlation identifiers;
- a required `model_card_ref` precondition;
- explicit fallback and rollback targets; and
- hooks that state human approval, canary evaluation, and registry publication
  boundaries.

It does not persist proposals or serve models.

Any future model promotion workflow must preserve dataset provenance, evaluation
evidence, explicit approval, version identity, and rollback information. It must
also remain within the product boundary in `CONTEXT.md` and the data policy in
[ADR-003](../decisions/ADR-003-data-policy.md). This page is an architecture
boundary, not a claim that a promotion dashboard, serving path, canary
evaluation, or external registry exists. Real model serving, canary health
evaluation, and external registry publication remain unimplemented.

## Contract boundary

The scaffold lives in `apps/api/app/promotion.py`. Its routes are mounted only
when `PROMOTION_PLATFORM_ENABLED` is explicitly set to a truthy value. No
default configuration, CI job, or documentation example enables that flag.
Tests construct a separate manually enabled test application to verify the
contract without changing the default API.

Every future real promotion must reference a model card. The current card for
the only API-served model-like artifact is
[baseline-rules-1](model-cards.md#baseline-rules-1). The nearest-centroid
artifact produced by `packages/py-ml` remains a local, non-serving experiment
until a separately authorized implementation supplies its own card and
acceptance evidence.
