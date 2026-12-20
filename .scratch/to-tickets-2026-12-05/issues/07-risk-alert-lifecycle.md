# Run an auditable risk and alert lifecycle

## Metadata
- Parent: #54
- Labels: `ready-for-agent`, `enhancement`
- Milestone: M5 Backend modular
- Project: #32
- Blocked by: T06

## What It Delivers
Deterministic fallback risk run and auditable alert lifecycle in authorized scope.

## Acceptance Criteria
- [ ] Risk run identifies fallback, input version and limitations.
- [ ] Alert transitions preserve actor, reason and state delta.
- [ ] Report distinguishes operational baseline from clinical/institutional claims.

## Validation
Execute a synthetic low-stock scenario through API and persistence and assert immutable audit records.

## Risks and Evidence
Model evidence remains separate from fallback evidence. Evidence: `requirements-m5-2026-12-05`, approved handoff.
