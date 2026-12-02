# ADR-024 — Auditable fallback when ML is unavailable

**Estado:** Accepted for MVP
**Fecha:** 2026-11-25
**Decisor:** Project owner

## Decision

If the approved ML model is unavailable, fails to load, or has been withdrawn,
DeepPharma may execute `baseline-rules-1`. Each degraded result must record the
cause, timestamp, baseline version, and `traceId`.

The result must be identified as `FALLBACK_DETERMINISTA`; it must never be
presented as an ML inference or as evidence of model performance.

## Consequences

- The system maintains controlled continuity.
- Operators can distinguish degraded operation from normal operation.
- Tests must cover model loading failure, withdrawal, and recovery.
