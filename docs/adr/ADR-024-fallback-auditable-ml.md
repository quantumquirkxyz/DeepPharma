# ADR-024 - Auditable fallback when ML is unavailable

**Estado:** Accepted for MVP
**Fecha:** 2026-11-25
**Decisor:** Project owner

## Decision

If the approved ML model is unavailable, fails to load, or has been withdrawn,
DeepPharma may execute `baseline-rules-1` only when that fallback is approved and
configured. Each degraded result records cause, timestamp, baseline version,
origin `FALLBACK_DETERMINISTA`, and `traceId`.

If no approved/configured fallback exists, the run is `BLOQUEADO` or `FALLIDO`
and no new result is published. The last valid result is retained and marked
`DESACTUALIZADO`; inventory is not silently changed. Persistence failure also
prevents publication of a new result.

## Consequences

- Operators distinguish degraded operation from normal ML inference.
- Tests cover model loading failure, withdrawal, fallback approval/configuration,
  persistence failure and recovery.
- This policy is shared with ADR-004, `ESC-CU03-01`, QA-03/07 and the catalogue.
