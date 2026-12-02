# ADR-042 — Shared Metadata Across Issues, PRs, and Project

**Status:** Accepted for the tracker
**Date:** 2026-11-25
**Decision maker:** Project owner

## Decision

The common metadata for Issues, PRs, and Project items will be expressed through
labels:

- `status:*`;
- `type:*`;
- `area:*`;
- `priority:*`;
- `risk:*`.

Issues and PRs are the objects that own the labels. The Project's native `Labels`
field projects them. The Project's native `Status` field will remain synchronized
with `status:*`; Priority or Risk will not be duplicated as custom fields.

Synchronization will be a verifiable operational rule, not a claim that GitHub
physically shares the same field between objects.

## Consequences

- Issues, PRs, and Project can be filtered with the same semantics.
- Status changes must update the Issue/PR and the Project.
- Synchronization automation must be verified; it must not be assumed that
  GraphQL creates it automatically.
- The specific Ticket–PR cycle is defined in `ADR-055`.
