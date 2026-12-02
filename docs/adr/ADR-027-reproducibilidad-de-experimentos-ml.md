# ADR-027 — Complete Reproducibility of ML Experiments

**Status:** Accepted for MVP
**Date:** 2026-11-25
**Decision maker:** Project owner

## Decision

Each ML experiment will retain:

- code version;
- pinned dependencies;
- seed;
- configuration;
- dataset schema and hash;
- partitions;
- documented or containerized environment;
- generated metrics and artifacts.

An outcome is not considered reproducible merely because the seed is retained.

## Consequences

- Experiments can be repeated and compared.
- Dependency changes require recording a new version.
- Artifact storage must distinguish models, datasets, and reports.
