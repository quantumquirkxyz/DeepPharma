# ADR-017 — Temporal validation and leakage prevention

**Status:** Accepted for MVP
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Decision

Inventory and risk data will be split while preserving temporal order.
Features, transformations, and statistics will be fit only using data
available during the training period. Each experiment will record
splits, windows, seed, and leakage controls.

## Consequences

- Evaluation using future information is avoided.
- The synthetic dataset must generate coherent timestamps and events.
- Metrics must not be compared across experiments with different splits without
  documenting the difference.
