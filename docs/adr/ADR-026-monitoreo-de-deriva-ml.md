# ADR-026 — ML Quality and Drift Monitoring

**Status:** Accepted for synthetic MVP
**Date:** 2026-11-25
**Decision maker:** Project owner

## Decision

The MVP will include a monitoring seam to record:

- input quality and completeness;
- feature distributions;
- target-variable distribution when available;
- changes between the reference dataset and the runtime dataset;
- performance metrics by partition;
- model status and degradation alerts.

Synthetic data will be used to validate the technical flow and comparison rules,
without presenting its results as evidence of institutional drift. Operational
thresholds must be configurable and must not be fabricated as real evidence.

## Consequences

- ML evaluation incorporates data quality, not only model metrics.
- Monitoring must retain the dataset, reference, and timestamp.
- The MVP requires controlled-change fixtures to test detection.
