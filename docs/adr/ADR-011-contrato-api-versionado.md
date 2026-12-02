# ADR-011 — Versioned API Contract

**Status:** Accepted
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Decision

The MVP public API uses `/api/v1`, OpenAPI as its contract, structured errors
with `traceId`, pagination and maximum collection limits, and idempotency keys
for mutating operations that may be retried.

## Consequences

- Breaking changes require a new version or a compatibility period.
- Consumers do not depend on free-form error messages.
- The API must reject payloads that exceed documented limits.
- The contract is tested through schema validation and integration tests.
