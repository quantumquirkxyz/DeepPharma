# Publish versioned API and domain-state contracts

## Metadata
- Parent: #53
- Labels: `ready-for-agent`, `enhancement`
- Milestone: M4 Contratos
- Project: #32
- Blocked by: T04

## What It Delivers
`/api/v1` contract slice with structured errors, limits, idempotency and typed domain states.

## Acceptance Criteria
- [ ] Operations have request/response/error schemas with traceId, authorization and limits.
- [ ] Same idempotency key yields one deterministic effect.
- [ ] INDETERMINADO, DESACTUALIZADO, ERROR, VACIO, fallback and failure are distinct.

## Validation
Run OpenAPI/contract tests for valid, invalid, unauthorized, stale and duplicate-retry paths.

## Risks and Evidence
Incompatible changes require controlled cutover and restore rollback. Evidence: `requirements-m4-2026-12-05`, approved handoff.
