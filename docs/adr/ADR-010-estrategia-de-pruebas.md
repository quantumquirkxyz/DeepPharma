# ADR-010 — Traceable Testing Strategy

**Status:** Accepted
**Date:** 2026-11-25
**Decision-maker:** Project Owner

## Decision

Each requirement will be verified through an appropriate combination of:

1. unit tests for rules and domain units;
2. integration tests for persistence, migrations, and adapters;
3. system tests for complete workflows;
4. acceptance tests for actor scenarios and objectives.

Each test will retain the requirement, scenario, version, environment, input,
expected result, actual result, status, and evidence. A designed test case is
not marked as approved without verifiable execution.

## Consequences

- Coverage is assessed by risk and traceability, not only by percentage.
- CU-06/SUS retains evidence separate from automated tests.
- Defects and limitations are recorded without concealing them.
