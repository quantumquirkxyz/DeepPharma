# ADR-058 — Initial Evaluation SLOs

**Status:** Accepted for the MVP benchmark, not for production
**Date:** 2026-11-26
**Decision-maker:** Project owner

## Decision

The reproducible MVP benchmark will use these initial objectives:

- Inventory read p95: ≤ 500 ms;
- p95 for validating a 1,000-row load: ≤ 2 s;
- Minimum throughput: ≥ 10 requests/s;
- Availability during the benchmark: ≥ 99%.

These values are evaluation thresholds for the approved environment, not a
statement of production availability.
