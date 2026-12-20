# Operate idempotent durable jobs

## Metadata
- Parent: #56
- Labels: `ready-for-agent`, `enhancement`
- Milestone: M7 Datos ML y Jobs
- Project: #32
- Blocked by: T09

## What It Delivers
Submit/status/result/cancel behavior with leases, retries, recovery and idempotent identity.

## Acceptance Criteria
- [ ] Lease recovery or retry yields one auditable effect.
- [ ] Cancellation and terminal failure are observable and bounded.
- [ ] Job evidence links to run and traceId.

## Validation
Run worker tests for success, transient failure, lease expiry, duplicate submit and cancellation.

## Risks and Evidence
Local worker is the MVP adapter. Evidence: `requirements-m7-2026-12-05`, approved handoff.
