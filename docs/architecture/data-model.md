# Logical Data Model

**Version:** 0.2
**Status:** Propuesta conceptual para planificación; no baseline aprobada ni producción
**Source:** glossary, use cases, data view, and traceability

## Main entities

| Entity | Purpose |
|---|---|
| `Usuario` | Identity and access |
| `Rol` | Authorized capabilities |
| `CentroSalud` | Operational scope |
| `Medicamento` | Medicine catalog |
| `InventarioActual` | Current state by medicine and center |
| `RegistroInventario` | Append-only update history |
| `ConjuntoDatos` | Received and versioned dataset |
| `Experimento` | Training/evaluation run |
| `Modelo` | Versioned predictive artifact |
| `PrediccionRiesgo` | Inference result with provenance |
| `AlertaDesabastecimiento` | Operational condition and alert state |
| `RevisionAlerta` | Human transition record; canonical name |
| `FuenteIntegracion` | External configuration and provenance |

## State separation

The model keeps independent fields: `run_state`, `risk_level`, `risk_origin`,
`risk_result_state`, `alert_state`, `inventory_state`, and
`publication/vigencia`. The MVP synchronous contract observes
`PENDIENTE`, `EJECUTANDO`, `COMPLETADO`, and `FALLIDO` when applicable. The
proposed extension adds `COMPLETADA_CON_LIMITACIONES`, `BLOQUEADO`, and deferred
worker/queue/scheduler semantics; this does not claim implementation and follows
ADR-005.

## Integrity rules

- `InventarioActual` identifies one medicine and one center; invalid imports do not mutate it.
- `RegistroInventario` does not delete history.
- `PrediccionRiesgo` references model, version, source, date, horizon and origin.
- `AlertaDesabastecimiento` references a prediction or operational condition and publication/vigencia.
- `RevisionAlerta` retains `estadoAnterior`, `estadoNuevo`, `actor`, `fecha`, and `observacion`.
- Invalid ADR-018 transitions are rejected without mutation; terminal alerts cannot be modified.
- `ConjuntoDatos`, `Experimento`, and `Modelo` retain versions and provenance.
- A `Modelo` requires evaluation and explicit approval before inference.
- `FuenteIntegracion` does not store secrets in plain text.
- If source/model is unavailable, the last valid result is retained and marked `DESACTUALIZADO`; inventory is not silently changed.

The historical naming correspondence is documented in the [alert-transition
migration note](notes/alerta-revision-migracion.md); current diagrams, API
contracts, and the canonical model use `RevisionAlerta` only.

## Open items

- Define physical keys, types, normalization, indexes and retention.
- Define migration and audit implementation.
- Confirm source contract and approved model registry.
