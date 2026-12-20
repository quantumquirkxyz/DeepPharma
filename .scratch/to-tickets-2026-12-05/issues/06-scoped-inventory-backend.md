# Deliver scoped inventory through the modular backend

## Metadata
- Parent: #54
- Labels: `ready-for-agent`, `enhancement`
- Milestone: M5 Backend modular
- Project: #32
- Blocked by: T05

## What It Delivers
Authorized inventory read path from persistence through `/api/v1` with provenance and audit evidence.

## Acceptance Criteria
- [ ] In-scope pharmacist can read synthetic inventory.
- [ ] Out-of-scope reads are deny-by-default with redacted errors.
- [ ] Rows preserve provenance, version, status, timestamps and evidence references.

## Validation
Run API integration and security-negative tests with two scopes and verify audit traceId.

## Risks and Evidence
Institutional source/unit contract remains deferred. Evidence: `requirements-m5-2026-12-05`, approved handoff.
