# Local execution plane

- Status: Current informative architecture
- Date: 2026-12-10
- Owner: Project maintainer
- Scope: Durable single-host jobs exposed by `/api/v1/jobs`
- Verification: `apps/api/tests/test_job_queue.py`, `apps/api/tests/test_jobs_api.py`, and `layered-execution-plane.json`

The execution plane is a cross-cutting seam inside the modular monolith. It is
not a separately deployed service. `SQLiteJobStore` provides a durable local
queue and `LocalJobWorker` drains bounded batches.

```text
POST /api/v1/jobs
        |
  scope + auth + payload validation
        |
  SQLiteJobStore: jobs / job_effects
        |
  claim -> lease -> handler -> one committed effect
        |
  completed | retrying | failed | cancelled
```

## Contract

- A job is identified by scope, type, idempotency key, and payload fingerprint.
- Public job types are registered before submission. Restricted fields are
  rejected and payload values are not returned in the public job projection.
- Claiming increments attempts and creates a worker lease. Expired leases are
  recovered; retry count is bounded.
- A worker may renew its lease. Only the lease owner may complete or fail the
  job.
- Completion writes one `job_effects` record and the terminal job state in one
  transaction. Reprocessing the same logical effect does not execute it twice.
- Cancellation is explicit. Running jobs cannot be cancelled through the current
  endpoint; pending and retrying jobs can be cancelled.
- Job responses carry `jobId`, `runId`, `traceId`, state, attempt limits, payload
  fingerprint/key names, result digest, and timestamps, but not payload values.

## Layer contract

The machine-readable fixture in `fixtures/layered-execution-plane.json` records
these permitted directions:

```text
presentation -> application -> domain
                         |
                         v
             execution -> infrastructure
                       -> data/ML
                       -> adapters
```

Domain policy must not depend on presentation or infrastructure details. The
fixture is an executable design check, not proof that every module has already
been physically isolated.

## Boundary and limits

The current worker is single-host and SQLite-backed. There is no distributed
broker, worker pool, scheduler service, or production delivery guarantee. The
local queue is useful for deterministic development and tests; extending it
requires explicit concurrency, recovery, security, and operations evidence.
