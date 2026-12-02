# ADR-003 — Reproducible ML and operational risk baseline

**Status:** Accepted
**Date:** 2026-11-25
**Decision maker:** Project owner

## Context

The MVP must demonstrate the ML workflow, but it has no authorized institutional
dataset and cannot claim clinical validity. The reproducible ML model must be
separated from the deterministic fallback.

## Decision

The MVP will include a reproducible ML pipeline using authorized synthetic or
public data, with records of the dataset, configuration, seeds, metrics, model
version, and limitations. It will also retain `baseline-rules-1` as a
deterministic fallback and comparison reference:

- `0–10`: `CRITICA`, operational probability `0.95`;
- `11–30`: `MEDIA`, operational probability `0.65`;
- greater than `30`: `BAJA`, operational probability `0.15`.

These figures are operational parameters of the fallback, not accuracy metrics
or clinical claims. The ML model's objective will be to classify simulated
future stockout risk over a configurable horizon, recorded for each run. The
label will be constructed from synthetic demand, stock, and replenishment
scenarios, not from the fallback's threshold itself. The ML model may be
declared evaluated only when the results have actually been executed and
archived.

When an approved ML model is unavailable, fails to load, or is withdrawn, the
system may explicitly use `baseline-rules-1` as the fallback. The degradation
must record the cause, time, baseline version, and `traceId`; the result must
never be presented as an ML inference.

## Consequences

- The workflow is reproducible and testable without institutional data.
- The fallback allows the tracer bullet to operate when the model is unavailable.
- ML metrics are not interpreted as clinical validity.
- Degradation is visible and auditable to operators and reviewers.
