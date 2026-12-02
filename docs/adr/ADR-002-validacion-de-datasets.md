# ADR-002 — Validation Before Applying Data

**Status:** Accepted
**Date:** 2026-11-25
**Decision:** DeepPharma Team

## Context

The operational inventory must not be altered by uploads containing schema,
type, reference, quantity, or duplicate errors.

## Decision

Every upload is recorded as an immutable `ConjuntoDatos` with its source,
version, status, record count, and errors. Only `VALIDO` datasets may be
applied by the import service. Validation does not mutate
`InventarioActual`.

## Consequences

- Errors are queryable and reproducible.
- Application will be a transaction separate from validation.
- The input schema must be versioned.
- An accepted upload does not imply that the data is institutionally
  accurate; only that it complies with the technical contract.
