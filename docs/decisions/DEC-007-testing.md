# DEC-007: Testing strategy

- Status: Accepted
- Date: 2026-12-10
- Owner: Project maintainer
- Scope: Verification of application and documentation behavior
- Verification: Run `npm test` and inspect the resulting evidence.

## Context

The product needs reproducible evidence at module and contract boundaries.

## Decision

Use focused unit tests for domain rules, integration tests for persistence and
API contracts, negative tests for authorization and invalid data, and
documentation checks for normative links and decision indexing. Tests must not
claim clinical validity or production readiness.

## Consequences

Evidence is scoped to the behavior actually executed; deferred capabilities
remain explicitly unverified.

## Alternatives considered

An end-to-end-only strategy would obscure seam failures and slow local feedback.

## Verification

Run the targeted test suite, `npm run traceability:requirements`, and
`npm run docs:check`.
