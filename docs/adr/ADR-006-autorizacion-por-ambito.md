# ADR-006 — Health Center Scope Authorization

**Status:** Accepted as a technical principle; institutional assignments pending
**Date:** 2026-11-25
**Decision-maker:** Project owner; institutional owner pending

## Context

RBAC defines capabilities, but does not determine which health centers each user
may view or modify.

## Proposed Decision

Separate:

1. **role:** which operation the user may execute;
2. **scope:** which centers the user may execute it against.

Queries and mutations must be filtered by explicit user-to-center assignments.
The absence of an assignment must result in denial, not global access.

## Consequences

- Prevents exposure between centers.
- Requires assignments, cross-center access tests, and scope administration.
- The RBAC matrix will remain provisional until institutional confirmation is received.
