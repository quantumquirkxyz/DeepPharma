# ADR-059 — Minimal MVP Domain States

**Estado:** Accepted for the MVP
**Fecha:** 2026-11-26
**Decisor:** Technical owner

## Decision

The MVP will use these minimal state machines:

- Dataset: `PENDIENTE → VALIDANDO → VALIDO | INVALIDO → APLICADO`.
- Riesgo: `PENDIENTE → CALCULADO | INDETERMINATE | FALLBACK_DETERMINISTA`.
- Inventario: `ACTUAL | DESACTUALIZADO`.
- Alertas: `NUEVA → RECONOCIDA → EN_REVISION → RESUELTA` or
  `DESCARTADA`, according to `ADR-018`.

Invalid transitions are rejected without mutation, and each auditable transition
retains the actor, date, previous state, new state, and reason when applicable.
