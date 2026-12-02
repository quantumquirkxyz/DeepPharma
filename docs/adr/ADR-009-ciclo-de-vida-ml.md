# ADR-009 — ML Model Lifecycle

**Estado:** Accepted
**Fecha:** 2026-11-25
**Decisor:** Project owner

## Decision

Every model must retain its dataset, configuration, seed, metrics,
limitations, and version. Its states are:

```text
ENTRENADO → EVALUADO → APROBADO → RETIRADO
```

Only an `APROBADO` model may be used for operational inference. The
deterministic baseline is maintained as a separate fallback and is not recorded
as an approved ML model.

The `EVALUADO → APROBADO` transition requires a reproducible report with
metrics, comparison against the fallback, temporal validation, limitations, and
explicit human review. No universal numerical thresholds are defined until
sufficient data and domain judgment are available.

## Consequences

- Automatically activating an unevaluated model is prevented.
- Metrics must come from actual runs.
- Retiring a model does not delete its history or previous predictions.
- The MVP needs entities or contracts for experiments and models even if the
  initial training uses fixtures.
