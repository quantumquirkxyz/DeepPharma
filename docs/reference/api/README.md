# API reference

This directory is the API lookup surface for DeepPharma. The current contract is documented by the running API and the route summaries in this directory.
The running implementation is the final authority for routes marked
`Implemented`; proposed resources remain explicitly marked.

## Contract map

| Topic | Document |
| --- | --- |
| Resource paths, common errors, authorization, and runtime behavior | [API contract](README.md) |
| API versioning | [ADR-005](../../decisions/ADR-005-api-versioning.md) |
| Authorization and scope | [ADR-006](../../decisions/ADR-006-authorization.md) |
| Testing expectations | [ADR-007](../../decisions/ADR-007-testing.md) |
| Operations and deferred runtime extensions | [ADR-008](../../decisions/ADR-008-operations.md) |

## Reading rules

- `/api/v1` is the versioned API prefix.
- A route marked `Implemented` documents current behavior; a `Conceptual` or
  `Not implemented` row is not a promise that the route exists.
- Authorization is deny-by-default and is evaluated for both role and scope.
- Historical aliases are labeled as aliases and must not be treated as new
  canonical resource names.
- The MVP is synchronous. Scheduler, queue, worker, and external delivery
  extensions remain deferred by `ADR-008`.
