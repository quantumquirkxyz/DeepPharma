# DEC-008: Operations boundary

- Status: Accepted
- Date: 2026-12-10
- Owner: Project maintainer
- Scope: Local operation, recovery, and observability
- Verification: Run the documented local checks and record environment and evidence scope.

## Context

Contributors need reproducible local operation without unsupported deployment
claims.

## Decision

Local development uses the documented SQLite-compatible setup and simulated
external seams. Backups, recovery, logs, and health evidence are documented
procedures; production deployment, external delivery, and organization-provided
recovery objectives remain out of scope until separately accepted.

## Consequences

Operational evidence is environment-specific and cannot be generalized to
production.

## Alternatives considered

Declaring production guarantees now would exceed available evidence.

## Verification

Run the documented local checks and record environment and evidence scope.
