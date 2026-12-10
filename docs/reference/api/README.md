# API reference

This directory is the API lookup surface for DeepPharma. The current contract
is documented in [`docs/implementation/api-contracts.md`](../../implementation/api-contracts.md).
The running implementation is the final authority for routes marked
`Implemented`; proposed resources remain explicitly marked.

## Contract map

| Topic | Document |
| --- | --- |
| Resource paths, common errors, authorization, and runtime behavior | [Initial API contracts](../../implementation/api-contracts.md) |
| API versioning | [DEC-005](../../decisions/DEC-005-api-versioning.md) |
| Authorization and scope | [DEC-006](../../decisions/DEC-006-authorization.md) |
| Testing expectations | [DEC-007](../../decisions/DEC-007-testing.md) |
| Operations and deferred runtime extensions | [DEC-008](../../decisions/DEC-008-operations.md) |

## Reading rules

- `/api/v1` is the versioned API prefix.
- A route marked `Implemented` documents current behavior; a `Conceptual` or
  `Not implemented` row is not a promise that the route exists.
- Authorization is deny-by-default and is evaluated for both role and scope.
- Historical aliases are labeled as aliases and must not be treated as new
  canonical resource names.
- The MVP is synchronous. Scheduler, queue, worker, and external delivery
  extensions remain deferred by `DEC-008`.
