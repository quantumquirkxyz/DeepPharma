# Enforce deny-by-default security and audit

## Metadata
- Parent: #57
- Labels: `ready-for-agent`, `enhancement`
- Milestone: M8 Seguridad y operación
- Project: #32
- Blocked by: T06, T10

## What It Delivers
Authentication, scope authorization, redaction and append-only audit across data and jobs.

## Acceptance Criteria
- [ ] Every endpoint denies missing/out-of-scope authorization.
- [ ] Secrets/restricted data are absent from code, logs, reports and fixtures.
- [ ] Audit captures actor, time, reason, state delta and trace.

## Validation
Run security-negative, secret-scan and audit-integrity tests over inventory, risk and jobs.

## Risks and Evidence
Retention approval remains an institutional decision. Evidence: `requirements-m8-2026-12-05`, approved handoff.
