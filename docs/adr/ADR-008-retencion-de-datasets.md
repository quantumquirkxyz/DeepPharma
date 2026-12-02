# ADR-008 — Dataset Retention and Versioning

**Status:** Accepted for synthetic fixtures; institutional retention pending
**Date:** 2026-11-25
**Decision-maker:** Project owner; privacy officer pending for institutional data

## Context

Datasets require provenance and reproducibility, but retention, archiving, deletion,
and data classification have not been defined.

## Decision

Datasets will be immutable by version and will retain their source, schema,
status, hash, actor, and date. The retention, classification, and deletion policy
must be approved before institutional data is used.

For the MVP with synthetic fixtures, controlled local storage will be permitted
only during the development/evaluation cycle. Each dataset may be deleted through
a documented operation; this does not define the production or institutional-data
retention period.

## Consequences

- A validation can be reproduced.
- Retention is not defined ad hoc without a data owner.
- A hash registry and query mechanism are required before declaring complete
  traceability.
- Reproducing a synthetic experiment requires retaining its configuration, seed,
  and hash before deleting the dataset.
