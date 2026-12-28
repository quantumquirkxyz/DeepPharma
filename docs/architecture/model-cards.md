# Model cards

- Status: Current boundary documentation
- Date: 2026-12-28
- Owner: Project maintainer
- Scope: Model-like artifacts in the synthetic, non-clinical Phase 5 boundary
- Verification: `npm run docs:check`; model-card contract and API response tests

This document is the repository model-card format and the current card for
`baseline-rules-1`. A model card is evidence and boundary documentation; it is
not an approval, clinical validation, production-readiness claim, or release
authorization.

## Required model-card format

Every future model-like artifact must provide these fields:

| Field                      | Required content                                           |
| -------------------------- | ---------------------------------------------------------- |
| `schema_version`           | Version of this documentation format                       |
| `model_id` / `version`     | Stable artifact identifier and version                     |
| `purpose`                  | Operational purpose and intended non-clinical use          |
| `status`                   | Current lifecycle state, including whether it can serve    |
| `training_data_provenance` | Exact provenance; Phase 5 is synthetic/fixture-only        |
| `method`                   | Rules or training method, including deterministic behavior |
| `evaluation`               | Evidence and metrics, without clinical interpretation      |
| `known_limitations`        | Material limitations and unvalidated dimensions            |
| `fallback_behavior`        | Whether and how the deterministic fallback is used         |
| `non_clinical_disclaimer`  | Explicit statement that this is not clinical use           |
| `references`               | Code, API metadata, and evidence links                     |

The card must say when an artifact is not serving. A future card may not infer
clinical validity, external deployment performance, or production availability from
synthetic evaluation, drift checks, registry preparation, or API exposure.

## `baseline-rules-1`

### Identity and status

- **Schema version:** `model-card-1`
- **Model ID:** `baseline-rules-1`
- **Version:** `1`
- **Status:** active deterministic operational fallback
- **Serving status:** this is the only model-like artifact currently used by
  the risk-evaluation API. It is not an ML-trained model and has no autonomous
  promotion or deployment path.
- **API reference:** risk and prediction results emit
  `modelo_version: "baseline-rules-1"` and `modelCardRef:
"docs/architecture/model-cards.md#baseline-rules-1"`.

### Purpose and method

`baseline-rules-1` provides a deterministic stockout-risk classification and
coverage fallback for the operational inventory workflow. It applies the
isolated rules in `apps/api/app/domain/risk/policies.py`; it is not a learned
predictor and does not make clinical decisions.

The fallback is fail-closed and remains behind the existing risk/application
boundary. It does not activate, publish, or promote an ML model.

### Data provenance

This card and its tests use **synthetic fixtures only**. No real external-source
data or patient data is used or introduced by this card. The artifact has no
training dataset because it is a deterministic
rule set.

### Evaluation evidence

The repository test suite verifies threshold classification, coverage behavior,
idempotent risk evaluation, persistence, and explicit fallback metadata. These
tests establish deterministic software behavior only. They do not establish
clinical validity, clinical utility, safety in care delivery, or performance at
any external deployment.

### Known limitations

- This is an operational stockout-risk signal, not a clinical prediction.
- It is not trained, calibrated, or validated against clinical outcomes.
- It has no claim of performance on real-world data.
- Its thresholds are explicit rules and may not represent future ML artifacts.
- `packages/py-ml` currently produces a local nearest-centroid experiment
  artifact for synthetic evaluation; that artifact is not served, published, or
  promoted by the current application.

### Non-clinical disclaimer

**This artifact is for synthetic, non-clinical operational software testing
only. It must not be used for diagnosis, treatment, triage, patient care,
clinical decision-making, or claims about real-world performance. No external
source integration or clinical deployment is present or implied.**

## Future artifacts

The consolidated `packages/py-ml` pipeline currently creates local experiment
results containing a model card structure and a nearest-centroid artifact, but
does not expose that artifact as a serving model. The future
feature-flagged promotion-platform work in #170 must remain disabled by default
and must add a separate model card before any serving contract can be
considered. Model-card documentation (#172) is therefore both current
documentation for `baseline-rules-1` and a forward-looking format for future
non-clinical synthetic artifacts.
