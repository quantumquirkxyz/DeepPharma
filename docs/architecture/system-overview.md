# System overview

- Status: Current informative architecture
- Date: 2026-12-10
- Owner: Project maintainer
- Scope: Runtime boundaries and dependency direction
- Verification: API module tests, web checks, and the architecture fixture validator

## Shape

The repository contains two application surfaces:

- `apps/api/` is a FastAPI application using SQLAlchemy and Alembic. SQLite is
  the default local store; PostgreSQL-compatible configuration is supported.
- `apps/web/` is the Next.js web client for inventory and operational-risk views.

The API is a modular monolith. Its routers expose versioned HTTP contracts and
call application logic in the same process. SQLAlchemy models and migrations
provide persistence. Dataset validation, deterministic baseline evaluation,
model metadata, drift observations, audit records, and simulated notifications
are local seams, not claims of external delivery.

```text
Browser / Next.js web client
            |
        /api/v1
            |
FastAPI presentation and contract layer
            |
Application workflows
  inventory | datasets | risk | alerts | jobs | catalog | admin
            |
Domain rules and authorization policy
            |
SQLAlchemy + Alembic | SQLite local / PostgreSQL-compatible
            |
Local job store, worker, data/ML modules, simulated adapters
```

## Dependency direction

1. Presentation validates requests, authenticates callers, applies the public
   route contract, and returns structured errors with `traceId`.
2. Application workflows coordinate inventory, dataset, risk, alert, model, and
   job operations.
3. Domain rules own validation, risk classification, alert transitions,
   idempotency, and publication invariants.
4. Persistence and adapters implement storage or external-source seams. They do
   not redefine domain policy.
5. The web client consumes the versioned API; it is not a second source of
   business rules.

The repository is not yet physically split into one package per layer. The
architecture describes the dependency policy and the current module boundaries;
module-level tests provide evidence where the implementation is combined.

## Public boundary

Public API routes use `/api/v1`. Authentication is provided by the token route;
data routes require a bearer identity and an authorized center scope.
Mutations use idempotency and optimistic version checks where applicable.
Structured errors include a stable code, message, details, and `traceId`.

Risk evaluation currently uses `baseline-rules-1`: stock at or below 10 is
critical, 11–30 is medium, and above 30 is low. This is a deterministic
operational rule, not a clinical or accuracy claim.

## Deferred by boundary

The current architecture does not imply a distributed service split, external
source integration, external notification delivery, deployment recovery
objectives, or production availability. Those would require a new accepted
contract and evidence under the decisions index.
