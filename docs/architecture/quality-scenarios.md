# Architecture verification scenarios

- Status: Current informative architecture
- Date: 2026-12-10
- Owner: Project maintainer
- Scope: Behavior that validates current architecture seams
- Verification: `npm run docs:check` and the referenced API tests

| Scenario | Expected evidence |
|---|---|
| Invalid inventory or dataset input | Validation fails without mutating inventory. |
| Out-of-scope read or mutation | Authorization denies access without data leakage. |
| Repeated mutation with the same idempotency key | The original result is replayed; a changed payload conflicts. |
| Alert transition | `RevisionAlerta` records actor, prior/new state, timestamp, and integrity data. |
| Job lease expiry | The job is recovered or terminally failed within its attempt bound. |
| Job completion replay | One `job_effects` record represents the durable effect. |
| Documentation contract drift | Links, indexes, and accepted decision references pass the documentation check. |

These scenarios scope evidence to local behavior. They do not establish clinical
validity, production availability, or external integration guarantees.
