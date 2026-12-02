# ADR-050 — Verifiable Status Synchronization

**Status:** Accepted as design; automation pending
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Decision

The correspondence between `status:*` labels and the Project's native
`Status` field will be implemented through verifiable automation, using
GitHub Actions or rules configured in the GitHub interface according to the
available capabilities.

`make-project` will not claim to create automation through GraphQL when the
API does not support it. Until the automation is verified, synchronization
will be marked as pending and will not be presented as guaranteed.

## Consequences

- The automation requires round-trip tests and duplicate handling.
- Incompatible manual changes must be detected or rejected.
- The Actions or UI configuration will be a separate operational artifact
  from the base Project.
