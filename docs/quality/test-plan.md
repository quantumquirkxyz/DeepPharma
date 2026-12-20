# Test Plan

- **Status:** Accepted
- **Owner:** Project maintainer
- **Date:** 2026-12-10
- **Scope:** Unit, integration, contract, negative, and documentation verification
- **Verification:** `npm test`, targeted API tests, and `npm run docs:check`

## Levels

- **Unit:** domain rules and isolated helpers.
- **Integration:** persistence, services, adapters, and component seams.
- **Contract:** API, schema, migration, and frontend boundaries.
- **System:** complete local workflows when implemented.
- **Negative:** invalid data, denied scope, and failure paths.
- **Documentation:** links, decision indexing, and evidence metadata.

Use the smallest level that proves the behavior. This follows
[ADR-007](../decisions/ADR-007-testing.md).

## Priority

1. Data validation and provenance.
2. Scoped authorization and auditability.
3. Inventory and alert lifecycle behavior.
4. Risk evaluation and deterministic fallback behavior.
5. Recovery, observability, and UI contracts.
6. Deferred performance, usability, and external assessments.

## Evidence requirements

Every executed test record includes an identifier, date, environment, revision,
data source, command or steps, expected and actual result, status, and link to
the output or defect. Catalog entries remain pending until those fields exist.
Do not infer clinical validity or production readiness from local test results.
