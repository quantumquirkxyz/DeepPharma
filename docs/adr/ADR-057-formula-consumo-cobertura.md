# ADR-057 — Consumption Formula and Coverage Days

**Status:** Accepted for the MVP
**Date:** 2026-11-26
**Decision-maker:** Project owner

## Decision

The average daily consumption will be the total number of consumed units divided
by the valid days in a rolling 30-day window.

```text
consumo_diario_promedio = unidades_consumidas / días_válidos
días_de_cobertura = stock_disponible / consumo_diario_promedio
```

If no valid consumption exists or the denominator is zero, coverage and risk will
be `INDETERMINATE`; they will never be interpreted as zero risk.

## Consequences

- The window and units are versioned and auditable.
- Insufficient data produces explicit uncertainty.
- Risk thresholds remain separate from the formula.
