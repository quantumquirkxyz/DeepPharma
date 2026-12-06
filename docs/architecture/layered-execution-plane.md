# Layered execution-plane seam

**Status:** local architecture contract for issue #62; not a production
execution platform
**Scope:** presentation, application, domain, infrastructure, data/ML,
external adapters, and execution-plane jobs

## Decision

DeepPharma remains a layered modular monolith. The execution plane is a
cross-cutting application seam, not a new deployable service:

```text
presentation -> application -> domain
                    |          |
                    v          v
              execution     ports/contracts
                    |          |
                    v          v
              infrastructure, data/ML, adapters
```

The direction is one-way. Inner policy does not import HTTP, SQLAlchemy,
filesystem, broker, provider, or worker details. Adapters implement contracts
owned by the domain/application boundary. The machine-readable contract and its
negative fixture are:

- `docs/architecture/fixtures/layered-execution-plane.json`
- `scripts/validate-layered-execution-plane.mjs`
- `tests/layered-execution-plane.test.mjs`

## Boundary ownership and test seams

| Boundary | Owner | Contract | Permitted direction | Test seam |
|---|---|---|---|---|
| Presentation | API/web adapters | versioned request, response, auth, and error shapes | calls application | HTTP/route contract |
| Application | use-case orchestration | commands/queries, outcome, `traceId`, evidence reference | calls domain and ports | application contract |
| Domain | business policy and state transitions | risk, alert, inventory, fallback, and publication invariants | depends on abstractions only | pure policy tests |
| Infrastructure | persistence and runtime services | repository/UoW, transaction, clock, telemetry | implements ports | SQLite/PostgreSQL adapter |
| Data/ML | dataset/model lifecycle | validated input, model/result provenance, digest | implements data/ML ports | deterministic fixture |
| External adapters | source/provider boundary | validated records, source identity, sync evidence | implements adapter ports | simulated-source contract |
| Execution plane | job lifecycle orchestration | submit/status/result/cancel and transition evidence | receives application commands and uses infrastructure ports | deterministic job-state fixture |

The current checkout is only partially separated: `apps/api/app/*.py` combines
route, application, and persistence concerns, and the referenced
`job_queue.py`, `jobs_api.py`, and `worker.py` modules are absent. This ticket
records that gap; it does not introduce a queue or claim that asynchronous
execution exists.

## Execution contract

The future job seam must make these properties explicit:

1. **Identity:** `(jobId, idempotencyKey)` identifies one logical effect.
2. **Transitions:** `PENDIENTE -> EJECUTANDO -> COMPLETADO|FALLIDO`; cancellation
   is an explicit terminal outcome and cannot silently publish a result.
3. **Lease:** a worker lease has an owner and expiry; expiry makes a job
   recoverable but does not authorize a second completed effect.
4. **Retry:** retries are bounded, observable, and preserve the same logical
   identity; non-retryable failures become `FALLIDO`.
5. **Cancellation:** cancellation is accepted only at a defined checkpoint and
   is correlated with the same `traceId`.
6. **Publication:** persistence succeeds before a new result is published;
   failures retain the last valid result and expose `DESACTUALIZADO` where the
   domain requires it.
7. **Evidence:** every transition and failure records `traceId`, timestamps,
   cause, and relevant input/result digests.

These are design invariants, not evidence of a running worker. SQLite remains
the local persistence target, while a production broker, scheduler, worker
pool, and operational SLOs remain deferred.

## Current gap report

| Expected seam | Local evidence at this fixed point | Gap |
|---|---|---|
| HTTP/presentation | FastAPI routes in `apps/api/app/main.py`, `inventory.py`, `catalog.py`, `datasets.py`, and `risk.py` | route and application orchestration are mixed |
| Persistence | `apps/api/app/database.py`, `models.py`, Alembic migrations, SQLite database | repository/UoW port is not extracted |
| Domain policy | risk and inventory functions plus model invariants | domain package is not isolated |
| Data/ML | requirements and architecture documentation | no dedicated `apps/api/app/data` or ML runtime module is present |
| External adapter | ADR-004 and synthetic-data policy | simulated adapter implementation is not present in this checkout |
| Jobs/execution plane | ADR-005 and design documents | no job store, API, worker, lease, retry, or cancellation runtime exists |

## Rejected alternative

**Microservice extraction now** is rejected. It would add broker, deployment,
network, authentication, and distributed-transaction failure modes before the
MVP has stable contracts or institutional operational objectives. The seam is
therefore enforced inside the modular monolith first; extraction remains a
future decision supported by the same contracts.

## Acceptance and limitations

The negative fixture must reject domain-to-infrastructure and domain-to-
presentation dependencies. The validator enforces the declared architecture
fixture, not every Python import. Repository-wide import enforcement is
deferred because the current API modules combine presentation, application, and
persistence concerns; owner `quantumquirkxyz` will address that mapping in
follow-up issue #63. Runtime job behavior requires a separate approved
implementation ticket, tests, security review, and operational evidence.
