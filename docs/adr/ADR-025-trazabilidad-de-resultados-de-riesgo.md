# ADR-025 — Risk Result Traceability

**Status:** Accepted for MVP
**Date:** 2026-11-25
**Decision-maker:** Project Owner

## Decision

Each risk result will record:

- origin: `MODELO_ML` or `FALLBACK_DETERMINISTA`;
- artifact version;
- dataset and experiment where applicable;
- horizon;
- timestamp;
- `traceId`;
- relevant configuration and limitations.

Historical results are not recalculated silently when the model, dataset, or
configuration changes. Every recalculation must be a new identifiable
execution.

## Consequences

- It is possible to reconstruct what produced an alert.
- Comparisons between models retain their context.
- Storage and API contracts must include lineage metadata.
