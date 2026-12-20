# Security Model

- **Status:** Accepted
- **Owner:** Project maintainer
- **Date:** 2026-12-10
- **Scope:** Open Source application security, data handling, and local evidence
- **Verification:** API authorization/security tests, documentation checks, and review against ADR-003 and ADR-006

This document defines the repository security baseline. It does not claim an
external security assessment, deployment certification, or clinical assurance.

## Identity and authorization

- Enforce bearer-token validation in the backend, not only in the web client.
- Apply role and resource scope together.
- Deny by default; users cannot elevate their own privileges.
- Audit reads, mutations, role changes, scope bindings, and denied actions.
- Do not expose data for an empty or unauthorized scope.

These rules are defined by [ADR-006](../decisions/ADR-006-authorization.md).

## Data and secrets

- Use only synthetic, public, or explicitly authorized data.
- Fixtures declare their source and imports retain origin, version, validation
  status, and date ([ADR-003](../decisions/ADR-003-data-policy.md)).
- Never commit secrets or place them in logs, fixtures, errors, or evidence.
- Treat missing data as unknown, not as proof of zero risk.
- Keep credentials in the environment or an approved secret store.

## Threats and required checks

Review cross-scope access, privilege escalation, token misuse, imported-file
injection, sensitive error/log leakage, and abuse of evaluation endpoints.
Evidence must include positive and negative authorization tests, secret review,
scope tests, and a redacted incident record. Repository tests are implementation
evidence, not a substitute for an independent assessment.
