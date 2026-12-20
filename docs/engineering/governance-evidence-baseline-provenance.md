# Sub-Spec: Governance Evidence and Baseline Provenance

**Status:** Sub-spec draft; documentary evidence only; no production deployment or production validation is claimed.
**Trace:** Parent Spec #2 → Sub-Spec #7 → Ticket #25.
**Criteria:** AC-01–AC-14, ADR-001.
**Version:** 0.1
**Date:** 2026-11-27

## 1. Problem

DeepPharma needs a durable, reviewable governance and traceability foundation before any MVP requirement can be considered executed. Current execution evidence is partial: some criteria have traceable tests, others have only an unexecuted design without execution, and none can be declared complete without a test oracle and an explicit evidence record.

This sub-spec defines the atomic requirements, observable acceptance criteria, verification seam, test oracle, and evidence expectation for each criterion AC-01–AC-14, under the governed exception in ADR-001.

## 2. Objectives

- Define atomic requirements traceable to Parent Spec #2 and the named criteria (AC-01–AC-14, ADR-001).
- Identify, for each criterion, the explicit seam, test oracle, and evidence expectation before declaring readiness.
- Mark unexecuted behavior as such so that it cannot be presented as complete.
- Preserve the ADR-001 exception without presenting anything that remains blocked or partial as automatic compliance.

## 3. Non-objectives

- Production certification.
- Clinical or organization-provided validity.
- Integrations outside the Parent Spec (real SALMI, external notifications, unauthorized data).
- Implementation of product behavior beyond the scope of traceability and evidence.

## 4. Acceptance criteria (traceability to AC-01–AC-14)

Each criterion states: atomic requirement, verification seam, test oracle, evidence expectation, and current status. The status reflects executed evidence, not design intent.

| ID | Atomic requirement | Seam | Test oracle | Evidence expectation | Status | Status source |
|----|-------------------|------|------------------|--------------------------|--------|------------------|
| AC-01 | Schema and type validation (US-01) | `Pydantic DatasetPayload` / validation API | `test_dataset_validation_persists_valid_source` | Valid source persistence | Partial | `docs/requirements/acceptance-traceability-mvp.md` |
| AC-02 | Detection of nonexistent references, duplicates, and invalid quantities (US-01) | `DatasetValidator` | `test_invalid_dataset_does_not_change_inventory` | Inventory unchanged on invalid load | Partial | `docs/requirements/acceptance-traceability-mvp.md` |
| AC-03 | Rejected load does not modify inventory (US-01) | Application transaction with rollback | `test_invalid_dataset_does_not_change_inventory` | No inventory changes after rejection | Executed | `docs/requirements/acceptance-traceability-mvp.md` |
| AC-04 | Load provenance, version, and status (US-01) | `ConjuntoDatos` persistence | `test_dataset_validation_persists_valid_source` | Record of source, version, and status | Partial | `docs/requirements/acceptance-traceability-mvp.md` |
| AC-05 | Reproducible versioned model or deterministic fallback (US-02) | `RiskEvaluator` | `test_risk_evaluation_creates_prediction_and_critical_alert` | Prediction and critical alert created | Partial | `docs/requirements/acceptance-traceability-mvp.md` |
| AC-06 | Prediction metadata and limitations (US-02) | `PredictionRead` | Risk integration | Level, probability, horizon, model, version, dataset, limitations | Partial | `docs/requirements/acceptance-traceability-mvp.md` |
| AC-07 | Reevaluation does not duplicate active alerts (US-03) | Risk integration | `test_risk_evaluation_creates_prediction_and_critical_alert` | No duplication of active alerts | Executed | `docs/requirements/acceptance-traceability-mvp.md` |
| AC-08 | Authorized alert status changes (US-03) | `test_token_scopes_follow_user_role` and alert patch | Partial | Only authorized roles change statuses | Partial | `docs/requirements/acceptance-traceability-mvp.md` |
| AC-09 | Transition: actor, previous status, new status, comment (US-03) | History assertions in risk integration | Partial | Transition fully recorded | Executed | `docs/requirements/acceptance-traceability-mvp.md` |
| AC-10 | Closed alerts cannot be modified | `ADR-006` | No executable terminal-state test yet | Closed alerts immutable | Not executed | `docs/requirements/acceptance-traceability-mvp.md` |
| AC-11 | Mock adapter complies with the integration port (US-04) | `ADR-003` | No adapter test exists yet | Adapter complies with the port | Not executed | `docs/requirements/acceptance-traceability-mvp.md` |
| AC-12 | Source failure does not silently mutate inventory (US-04) | `ADR-003` | No failure integration test exists yet | Inventory without silent mutation | Not executed | `docs/requirements/acceptance-traceability-mvp.md` |
| AC-13 | Synchronization records source, result, and error (US-04) | `ADR-003` | No synchronization test exists yet | Record of source, result, and error | Not executed | `docs/requirements/acceptance-traceability-mvp.md` |
| AC-14 | Mock notifications: attempt, result, error, retry (US-04) | `ADR-008` | No notification adapter test exists yet | Record without real organization-provided delivery | Not executed | `docs/requirements/acceptance-traceability-mvp.md` |

**Status legend:** `Executed` = test with direct evidence for the criterion; `Partial` = tracer bullet covers only part of the criterion; `Not executed` = design or ADR exists without executable evidence.

## 5. Verification seam and test oracle

**Primary seam:** JSON artifact provenance validation through the dependency-free SHA-256 validator with path-containment checking and atomic report writing (implemented in Ticket #25, branch `issue/25-artifact-provenance-validation`).

- Input: JSON artifact with `sourceArtifacts` and `sourceDigests` (`sha256:<64 hex>`).
- Oracle: the validator computes SHA-256 over the current bytes and compares it with the declared digest; it returns `0` only when all references pass.
- Report statuses: `passed`, `failed`, `invalid`; a partial failure is preserved as auditable and is not confused with success.

**Secondary seam (where applicable):** API behavior through `uv run pytest` in `apps/api`.

**Validation commands:**
- `python3 -m json.tool` on requirements and architecture JSON artifacts.
- `python3 .agents/skills/platform/artifacts/validate_provenance.py <artefacto> --root . --report <reporte>`
- `uv run pytest` (only for API behavior where applicable).
- `git diff --check`.

## 6. Trace and dependencies

- Parent Spec #2 must maintain `status:ready` or higher. Evidence: issue #7 (the source of truth for the sub-spec) states in Dependencies, "Parent Spec #2 must remain status:ready or higher", and marks it as satisfied (status:ready). Trace: Parent Spec #2 → Sub-Spec #7 → Ticket #25 (line 4).
- Hierarchy alone does not imply an execution blocker; a real execution prerequisite is required for each criterion.
- Ticket #25 (provenance artifact) is the immediate consumer and already implements the seam validator.
- ADR-001 records the temporary automatic-refinement exception; this sub-spec preserves it and does not present it as successful execution.

## 7. Risks

- Medium risk: review evidence is required before implementation.
- Existing partial coverage must not be confused with complete coverage.
- SHA-256 demonstrates accidental or deliberate content integrity; it does not authenticate the producer or establish that the declared source is authoritative.
- `Not executed` criteria cannot be declared complete without an executable test and evidence.

## 8. Validation

- `git diff --check`: must pass on the modified tree.
- `python3 -m json.tool` on each reference JSON artifact.
- Execution of the provenance validator with an archived validation report.
- `uv run pytest` for API behavior where applicable (regression of the existing suite).

## 9. Associated evidence

- `docs/requirements/acceptance-traceability-mvp.md`: AC-01–AC-14 matrix with statuses.
- `docs/quality/evidence-register.md`: record of executed and unexecuted evidence.
- `docs/decisions/ADR-001-documentation-authority.md`: governed refinement exception.
- `.agents/skills/platform/artifacts/provenance/issue-25-validation-report.json`: archived provenance validation report.
- `docs/engineering/baseline-closure-checklist.md`: documentation-refinement closure checklist.

## 10. Definition of Done for this sub-spec

- Each atomic requirement has a declared seam, oracle, and evidence expectation.
- Each AC-01–AC-14 criterion has an explicit status (`Executed`, `Partial`, or `Not executed`).
- Unexecuted behavior is marked and is not presented as complete.
- `git diff --check` passes on the modified tree.
- The reference JSON artifacts validate with `python3 -m json.tool`.
