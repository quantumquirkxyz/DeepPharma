# ADR-030 — Append-Only and Integrity-Preserving Audit

**Estado:** Accepted for MVP
**Fecha:** 2026-11-25
**Decisor:** Project owner

## Decision

Audit events for imports, predictions, degradations, alert transitions, and
human decisions will be append-only. Each event will retain the originating
actor or system, action, timestamp, `traceId`, minimum context, and outcome.

Corrections will be recorded as new related events; historical records will not
be edited silently. Integrity must be verifiable through an identifier, hash,
or documented equivalent mechanism.

## Consequences

- The audit can reconstruct the sequence of an operation.
- Deletion or retention must comply with the applicable data policy.
- Tests must detect direct mutations and broken relationships.
