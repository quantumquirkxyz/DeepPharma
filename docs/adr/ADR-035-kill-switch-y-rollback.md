# ADR-035 — Auditable Kill Switch and Rollback

**Status:** Accepted for MVP
**Date:** 2026-11-25
**Decision maker:** Project owner

## Decision

The MVP will have explicit mechanisms to disable:

- an ML model;
- notification delivery;
- a faulty external integration.

When a capability is disabled, the system must apply the corresponding
fallback or leave the flow in a safe state. Each action will record
authorization, reason, timestamp, actor, scope, and outcome.

## Consequences

- Containment can be executed without changing code.
- Rollback does not delete historical results or evidence.
- Tests must cover activation, deactivation, recovery, and permissions.
