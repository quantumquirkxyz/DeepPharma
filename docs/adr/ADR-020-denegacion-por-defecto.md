# ADR-020 — Default Denial for Data Endpoints

**Status:** Accepted
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Decision

Every endpoint that exposes or modifies data requires authentication and
authorization. This includes catalogs, inventory, datasets, predictions,
alerts, auditing, and integrations.

Only the following are considered public:

- minimal health/readiness endpoints;
- token issuance, with protection against abuse and external credentials.

## Consequences

- The interface cannot be used as the sole security barrier.
- Tests must cover anonymous access, insufficient roles, and incorrect scope.
- The catalog is no longer an implicit exception.
