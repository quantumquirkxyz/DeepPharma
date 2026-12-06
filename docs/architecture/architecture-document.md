# Software Architecture Document

**Version:** 0.3
**Status:** Baseline local implementada y verificada; no baseline institucional ni producción
**Methodology:** RUP / UML 2.5.1 / 4+1 parcial
**Primary ADR:** `ADR-001-monolito-modular-en-capas.md`

## 1. Purpose

Describe the implemented local architecture and its relationships to
requirements, use cases, quality, data and deployment. Local implementation
evidence is distinct from institutional approval and production readiness.

## 2. Architectural goals

- Traceability between use cases and modules.
- High cohesion and low coupling through layers and ports.
- Data/model validation and reproducibility.
- Decoupled external integration and model storage.
- Role- and scope-based security.
- Reproducible deployment planning.

## 3. Architectural style and state contract

DeepPharma remains a layered modular monolith. The MVP synchronous contract uses
`PENDIENTE`, `EJECUTANDO`, `COMPLETADO`, and `FALLIDO` when applicable (ADR-005).
`COMPLETADA_CON_LIMITACIONES` and `BLOQUEADO` remain domain states where
applicable. The execution-plane contract is documented separately in
[`layered-execution-plane.md`](layered-execution-plane.md), but the current
checkout does not contain a durable SQLite worker queue, job API, worker, lease,
retry, or cancellation runtime. A shared production broker/worker deployment is
also deferred. Run state remains separate from risk level/origin/result, alert
state, inventory state and publication/vigencia.

## 4. RUP / 4+1 views

- **Use cases:** `ESC-CU03-01`, `ESC-CU04-01`, `ESC-CU04-02`; F2 `ESC-CU04-03/04` remain subflows.
- **Logic:** domain entities, application responsibilities, input/output ports and adapters.
- **Processes:** general event relationship plus three detailed diagrams.
- **Implementation:** modular monolith with dataset pipeline, reproducible local ML, model registry/drift services, reports/admin routes, opt-in security hardening and observability.
- **Deployment:** local Docker Compose with browser, frontend/API, PostgreSQL and worker; production scheduler/broker, secret store, TLS and capacity controls remain pending.
- **Data:** inventory, predictions, alerts, users, experiments and models.

This remains a partial 4+1 delivery: local logic, processes, deployment and
scenarios are evidenced; institutional data physicalization, external service
integration and production operations are pending.

## 5.1 Implemented local seams

- Reproducible ML experiments use canonical inputs, temporal partitioning,
  configuration/dataset/artifact digests, metrics and operational explanations.
- Migration `012_model_registry_and_drift` persists model metadata, lifecycle
  events and drift observations with a local hash-chain audit trail.
- `GET /ready` evaluates the database dependency and returns `503` when not ready;
  `GET /health` remains a liveness check.
- Reports, dataset validation and administrative users/roles are exposed through
  API routes and rendered by the frontend workspace panels.
- Dockerfiles, Compose health checks and CI validation are repository artifacts;
  execution-plane runtime support and production operation are not asserted.

## 5. Canonical naming

`RevisionAlerta` is the current name for human transition history. The historical
naming correspondence is retained only in the [migration note](notes/alerta-revision-migracion.md)
and does not define current API, diagrams or models.

## 6. Status

The 105 API tests and 7 frontend tests, with frontend checks and documented local validation evidence
validation support the implemented-local status. Approval, production
availability, measured operational SLOs, shared queue/registry infrastructure,
institutional authorization, clinical validation and real SALMI integration
remain unclaimed.
