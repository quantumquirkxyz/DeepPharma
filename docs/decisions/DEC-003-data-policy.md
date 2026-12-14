# DEC-003: Data policy

- Status: Accepted
- Date: 2026-12-10
- Owner: Project maintainer
- Scope: Data used by development, fixtures, and product workflows
- Verification: Run the data-policy tests and `npm run docs:check`.

## Context

Data provenance and safe handling are required for reproducible operational
signals.

## Decision

Only synthetic, public, or explicitly authorized data may be used. Fixtures
declare their source. Data imports preserve origin, version, validation status,
and date; corrections create a new version. Unvalidated data is not used for
training or evaluation.

## Consequences

No private or organization dataset is implied by local development, and no
production data claim is made.

## Alternatives considered

Allowing unrestricted sample data would make provenance and authorization
unverifiable.

## Verification

Dataset validation tests and documentation link checks must pass.
