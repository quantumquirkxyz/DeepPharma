# Enforce governance metadata and Skills parity

## Metadata
- Parent: #50
- Labels: `ready-for-agent`, `enhancement`
- Milestone: M1 Setup y gobernanza
- Project: #32
- Blocked by: T01

## What It Delivers
A governance check rejecting incomplete work-item metadata and proving canonical/compatibility Skills provenance.

## Acceptance Criteria
- [ ] Owner, source, criteria, evidence, labels, milestone, project and phase are required.
- [ ] Project #32 mappings are represented.
- [ ] Canonical Skills, compatibility symlinks and lockfile pass parity checks.

## Validation
Run governance validation, `validate-skills`, compatibility dry-run and missing-field fixtures.

## Risks and Evidence
Project mutation is excluded from dryRun. Evidence: `requirements-m1-2026-12-05`, approved handoff.
