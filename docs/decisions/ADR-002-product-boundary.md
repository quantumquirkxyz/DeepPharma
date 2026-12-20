# ADR-002: Product boundary

- Status: Accepted
- Date: 2026-12-10
- Owner: Project maintainer
- Scope: Open Source product capabilities and exclusions
- Verification: Review against `CONTEXT.md` and run the repository test and documentation gates.

## Context

DeepPharma manages medicine inventory and operational stockout-risk signals.

## Decision

The product includes inventory records, dataset validation and import,
reproducible operational-risk evaluation, deterministic fallback rules, alert
lifecycle management, scoped authorization, auditability, local development,
and simulated external-source seams. It excludes clinical decisions,
unauthorized private data, real external integrations, and production claims.

## Consequences

Outputs are operational signals, never diagnoses, treatment recommendations, or
therapeutic decisions.

## Alternatives considered

Expanding into clinical decision support would exceed the current product
purpose and evidence boundary.

## Verification

Review against `CONTEXT.md` and run the repository test and documentation gates.
