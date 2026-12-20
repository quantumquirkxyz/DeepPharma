# Prove backup, restore and rollback safety

## Metadata
- Parent: #57
- Labels: `ready-for-agent`, `enhancement`
- Milestone: M8 Seguridad y operación
- Project: #32
- Blocked by: T11

## What It Delivers
Recorded rehearsal for backup, incompatible migration, kill switch, post-checks and restoration rollback.

## Acceptance Criteria
- [ ] Verified backup precedes rehearsal.
- [ ] Failed post-checks trigger restoration and preserve evidence.
- [ ] Readiness, metrics, redacted logs and degradation are observable.

## Validation
Execute migration/restore drill and inspect evidence including failure path.

## Risks and Evidence
RPO/RTO, downtime and rollback authority are not invented. Evidence: `requirements-m8-2026-12-05`, approved handoff.
