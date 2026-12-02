# ADR-031 — Restricted Audit Access

**Status:** Accepted for MVP
**Date:** 2026-11-25
**Decision maker:** Project owner

## Decision

Audit access is protected by role and scope:

- a pharmacist may view only the history of authorized operations;
- administrators or auditors may view the complete audit history within their scope;
- no user may modify or delete events;
- audit queries also generate traceability.

Specific administrative access by facility remains subject to pending
institutional assignments.

## Consequences

- The audit trail does not become a source of lateral data exposure.
- Tests must cover reads outside the permitted scope and insufficient roles.
- The system must distinguish operational audit data from technical logs.
