# M3 Specification and Architecture Handoff

**Issue:** #52
**Status:** local architecture handoff; not an institutional or production
approval
**Source:** approved M3 specification, ADR-001, ADR-004, ADR-005, ADR-024 and
ADR-052

## 1. Boundary contract

DeepPharma uses one layered modular monolith. Dependencies point inward toward
policy and outward through ports; no boundary below may import presentation or
infrastructure details.

| Boundary | Owner | Contract | Direction | Test seam |
|---|---|---|---|---|
| Presentation | API/web adapters | versioned requests, responses, auth and structured errors | calls application | HTTP/route contract |
| Application | use-case orchestration | commands, queries, outcomes, `traceId` and evidence references | calls domain and ports | application contract |
| Domain | business policy | inventory, risk, alert, fallback and publication invariants | depends on abstractions only | pure policy tests |
| Infrastructure | persistence and runtime services | repository/UoW, transaction, clock and telemetry ports | implements ports | SQLite/PostgreSQL adapter |
| Data/ML | dataset and model lifecycle | validated inputs, model/result provenance and digests | implements data/ML ports | deterministic fixture |
| External adapters | source/provider boundary | validated records, source identity and synchronization evidence | implements adapter ports | simulated-source contract |
| Execution plane | job lifecycle orchestration | submit, status, result, cancel and transition evidence | receives application commands; uses infrastructure ports | deterministic job-state fixture |

The machine-readable direction contract is
[`fixtures/layered-execution-plane.json`](fixtures/layered-execution-plane.json),
validated by `scripts/validate-layered-execution-plane.mjs`.

## 2. Execution-plane semantics

The execution plane is a cross-cutting application seam, not a new deployable
service. A logical effect is identified by `(jobId, idempotencyKey)`.

- State transitions are `PENDIENTE -> EJECUTANDO -> COMPLETADO|FALLIDO`;
  cancellation is an explicit terminal outcome.
- A worker lease has an owner and expiry. Expiry permits recovery but never a
  second completed effect.
- Retries are bounded, observable and preserve logical identity.
- Cancellation is accepted only at a defined checkpoint and retains the same
  `traceId`.
- Persistence succeeds before result publication; a failed run retains the last
  valid result and exposes `DESACTUALIZADO` where required.
- Every transition and failure records `traceId`, timestamp, cause and relevant
  input/result digests.

These are design invariants. The current checkout does not claim a queue,
worker, broker, lease runtime or asynchronous job API; those require a separate
approved implementation ticket.

## 3. Specification hierarchy and gates

ADR-052 defines the hierarchy:

1. A **Parent Spec** is published from an approved, non-stale
   `RequirementsArtifact`.
2. A **Sub-Spec** is derived from the parent and must have concrete criteria,
   risks, dependencies, an approved architecture/design handoff, and a native
   GitHub sub-issue link to its parent.
3. A **Ticket** is generated only from a concrete, approved sub-spec and
   declares its blocking edges, owner, evidence and test seam.
4. Implementation creates a short-lived issue branch, validates each tracer
   bullet and hands off the exact commit to publication; it does not push or
   merge.

Each level keeps its own provenance, acceptance criteria and evidence. A
missing, stale or unapproved upstream artifact blocks the next level rather
than being regenerated from conversation context.

## 4. Alternatives and rejected complexity

| Alternative | Benefits | Costs / risks | M3 decision |
|---|---|---|---|
| Layered modular monolith | One deployment boundary, local transactions, explicit ports and a reversible extraction path | Requires discipline to keep dependency directions enforceable | **Selected** for the MVP |
| Microservices | Independent deployment and service-level scaling | Adds broker, network authentication, deployment and distributed-transaction failure modes before contracts and operating objectives are stable | Rejected for M3 |
| Serverless/event-first runtime | Elastic execution and managed infrastructure | Adds provider coupling, asynchronous debugging and delivery/replay complexity before the execution contract is implemented | Deferred; not justified by current MVP needs |

The modular monolith is selected because it satisfies the required boundaries
without paying distributed-system complexity before stable contracts or
institutional operating objectives exist. Microservice extraction remains a
future option supported by the same ports and contracts.

The current API is only partially separated: route, application and persistence
concerns still coexist in some modules. This is a recorded implementation gap,
not an implicit claim that the target architecture is already fully enforced.
Repository-wide dependency enforcement and runtime job behavior remain separate
follow-up work.

## 5. Evidence map

| Acceptance criterion | Evidence |
|---|---|
| Layer boundaries identified | Sections 1–2 and the machine-readable fixture |
| Owner, contract, direction and test seam per boundary | Section 1 |
| Worker/job, idempotency and failure semantics | Section 2 and `layered-execution-plane.md` |
| Parent, sub-spec and ticket gates | Section 3 and ADR-052 |
| Alternatives and rejected complexity | Section 4 and ADR-001/ADR-005 |

This handoff records local, reproducible design evidence only. It does not
authorize production deployment, institutional acceptance or clinical claims.
