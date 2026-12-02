# ADR-016 — ML Evaluation Metrics

**Status:** Accepted for MVP
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Decision

Each risk-classification experiment will report, where applicable:

- precision;
- recall;
- F1;
- confusion matrix;
- PR-AUC;
- comparison against `baseline-rules-1`;
- class distribution and limitations.

Accuracy will not be used as the sole metric. Thresholds for approving a model
remain open until sufficient data, context, and domain judgment are available.

## Consequences

- Experiments will be comparable.
- Results must retain the dataset, split, and configuration.
- The metrics do not prove clinical or institutional validity.
