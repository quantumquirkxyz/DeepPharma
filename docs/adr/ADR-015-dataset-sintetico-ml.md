# ADR-015 — Synthetic dataset for the first ML experiment

**Status:** Accepted for MVP
**Date:** 2026-11-25
**Decision maker:** Project owner

## Decision

The first ML experiment will use a reproducible synthetic dataset that simulates
inventory, demand, replenishment, and future stockout occurrence. The target
variable will be future risk within a configurable horizon.

The label will not be derived directly from the classes produced by the
fallback `baseline-rules-1`; the fallback will be used as a comparative
reference.

## Reproducibility

Each dataset will retain the seed, generator and version, simulation parameters,
schema version, generation date, hash, and training, validation, and test
partitions.

## Limitations

The synthetic dataset supports testing engineering, workflow, and reproducible
evaluation, but it does not demonstrate institutional or clinical validity, or
the ability to generalize to real-world data.
