# Security and Privacy Model

**Status:** Proposed; pending institutional validation.

## Identity and Authorization

- OAuth2 Bearer/JWT for the tracer bullet.
- RBAC in the backend, not only in the interface.
- Separate the role from the health-center scope.
- Apply least privilege and deny by default.
- Audit role changes, assignments, and sensitive actions.

## Data

- Do not store secrets in code, logs, or fixtures.
- Classify data as synthetic, public, or authorized institutional data.
- Do not use institutional data until authorization and an approved retention
  policy are in place.
- Do not present the absence of data as zero risk.

## Threats to Review

- cross-center access;
- privilege escalation;
- expired or reused tokens;
- dataset exposure;
- injection through imported files;
- leakage through errors and logs;
- abuse of evaluation endpoints.

## Required Evidence

- positive and negative authorization tests;
- secret review;
- per-center scope tests;
- approved retention policy;
- incident and response records.
