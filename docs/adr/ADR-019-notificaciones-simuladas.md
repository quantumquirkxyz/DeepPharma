# ADR-019 — Simulated Notifications

**Status:** Accepted for MVP
**Date:** 2026-11-25
**Decision-maker:** Project Owner

## Decision

Critical alerts may activate a simulated/logging notification adapter in the MVP. Institutional notification and real delivery are outside MVP and require an explicit contract, authorization, and external configuration.
The adapter will record the logical recipient, event, attempt, result,
error, `traceId`, and retry status without sending real messages.

## Rules

- An alert is not equivalent to a sent notification.
- A retry must be idempotent.
- Failures must not silently change the alert's state.
- Institutional channels require a contract, authorization, and external
  configuration.

## Consequences

- The flow can be tested without credentials or real providers.
- A replaceable notification port is required.
- Fixture delivery metrics are not presented as real availability.
