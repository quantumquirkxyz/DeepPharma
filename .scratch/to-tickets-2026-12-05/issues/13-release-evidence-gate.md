# Gate the release candidate with complete evidence

## Metadata
- Parent: #58
- Labels: `ready-for-agent`, `enhancement`
- Milestone: M9 Validación y release
- Project: #32
- Blocked by: T08, T12

## What It Delivers
Deterministic release gate and package distinguishing verified local/academic evidence from deferred institutional approval.

## Acceptance Criteria
- [ ] Requirements map to evidence, tests and residual risks.
- [ ] SC-01..SC-14 and technical/security/accessibility/reproducibility/restore gates pass or remain explicitly unresolved.
- [ ] Decision names owner, evidence status, open blockers and rollback authority.

## Validation
Run the full gate set, traceability closure, rehearsal evidence review and `git diff --check`.

## Risks and Evidence
No automatic production release or institutional decision closure. Evidence: `requirements-m9-2026-12-05`, approved handoff.
