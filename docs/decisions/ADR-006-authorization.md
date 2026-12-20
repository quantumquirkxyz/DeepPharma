# ADR-006: Scoped authorization

- Status: Accepted
- Date: 2026-12-10
- Owner: Project maintainer
- Scope: User actions and data access
- Verification: Run authorization and API contract tests.

## Context

Operational inventory and alert actions must be limited to authorized scope.

## Decision

Authorization is deny-by-default and is evaluated by role and resource scope.
Users cannot elevate their own privileges. Read access and mutations are
audited, and an empty or unauthorized scope binding must not expose data.

## Consequences

Every mutating route needs an authorization check and an auditable outcome.

## Alternatives considered

Role-only authorization without scope would overexpose multi-tenant data.

## Verification

Positive and negative authorization tests cover scoped reads, mutations, and
privilege escalation attempts.
