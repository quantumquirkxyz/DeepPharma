# Freeze the evidence-pinned baseline

## Metadata
- Parent: #49
- Labels: `ready-for-agent`, `enhancement`
- Milestone: M0 Baseline
- Project: #32
- Blocked by: none

## What It Delivers
A reproducible baseline manifest, evidence classification and rollback boundary without implementation or institutional claims.

## Acceptance Criteria
- [ ] Declared sources have SHA-256 digests and links resolve.
- [ ] Evidence states and rollback boundary are recorded.
- [ ] Validation and `git diff --check` results are retained.

## Validation
Run source-link/digest validation, documented repository gates and `git diff --check`.

## Risks and Evidence
PDFs are design evidence only. Evidence: `requirements-m0-2026-12-05`, approved architecture/design handoff.
