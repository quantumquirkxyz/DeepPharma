# ADR-022 — Reproducible Performance Measurement

**Status:** Accepted; initial objectives established by ADR-058
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Decision

The MVP will treat latency, throughput, payload size, and training time as
measurable hypotheses. Benchmarks must record:

- code version;
- environment and resources;
- dataset and volume;
- configuration;
- applied workload;
- percentiles and errors;
- result and limitations.

Results will only be converted into production SLOs after a representative
environment has been selected and the evidence reviewed. ADR-058 establishes
only initial evaluation objectives; they are not presented as production
availability.

## Consequences

- Comparisons between runs require equivalent conditions.
- Local performance is not presented as production performance.
- Operational limits must be documented together with error responses.
