# ADR-005: API versioning

- Status: Accepted
- Date: 2026-12-10
- Owner: Project maintainer
- Scope: Public HTTP API
- Verification: Run API contract tests and `npm run docs:check`.

## Context

Clients need a stable compatibility boundary while the MVP evolves.

## Decision

Public MVP routes use the `/api/v1` prefix. Changes that break the v1 contract
require a new version and an explicit migration note. Internal seams do not
become public contracts by implication.

## Consequences

Consumers can distinguish compatible changes from a version migration.

## Alternatives considered

Unversioned routes make compatibility and migration responsibilities ambiguous.

## Verification

API contract tests and the documented API reference verify the v1 prefix.
