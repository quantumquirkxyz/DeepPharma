# ADR-033 — Protection of Restricted Datasets

**Status:** Accepted as a technical requirement; institutional parameters pending
**Date:** 2026-11-25
**Decision maker:** Project owner

## Decision

The restricted original-dataset repository must require:

- encryption at rest;
- encryption in transit;
- least privilege;
- access logging;
- documented credential rotation;
- separation of secrets by environment;
- prohibition of secrets in the Git repository.

The specific algorithms, provider, and periods will be defined according to the
approved environment and institutional policy.

## Consequences

- Local fixtures must not normalize unsafe practices.
- Restores and exports require equivalent controls.
- Access evidence must respect the dataset classification.
