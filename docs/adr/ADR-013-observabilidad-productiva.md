# ADR-013 — Production Observability Design

**Status:** Accepted
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Decision

DeepPharma will design production observability with:

- structured logs and secret redaction;
- `traceId` and request correlation;
- metrics for latency, errors, volume, jobs, data, and alerts;
- distributed tracing when separate processes exist;
- operational dashboards;
- alerts for errors, degradation, external sources, and jobs;
- auditing of sensitive actions.

The numerical values for SLOs, thresholds, and alert windows will be defined
after measuring the target environment. SLOs will not be made up.
