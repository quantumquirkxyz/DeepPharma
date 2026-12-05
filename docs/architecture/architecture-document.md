# Software Architecture Document

**Version:** 0.2
**Status:** Propuesta conceptual para planificación; no baseline aprobada ni producción
**Methodology:** RUP / UML 2.5.1 / 4+1 parcial
**Primary ADR:** `ADR-001-monolito-modular-en-capas.md`

## 1. Purpose

Describe the candidate DeepPharma architecture and its relationships to
requirements, use cases, quality, data and deployment. This is an academic
architecture projection, not evidence of implementation.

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
`COMPLETADA_CON_LIMITACIONES`, `BLOQUEADO`, scheduler, queue and worker are a
`<<propuesto>>`/`<<diferido>>` conceptual extension, not an implementation claim;
the current MVP is synchronous and uses only the four states above. Run state is kept
separate from risk level/origin/result, alert state, inventory state and
publication/vigencia.

## 4. RUP / 4+1 views

- **Use cases:** `ESC-CU03-01`, `ESC-CU04-01`, `ESC-CU04-02`; F2 `ESC-CU04-03/04` remain subflows.
- **Logic:** domain entities, application responsibilities, input/output ports and adapters.
- **Processes:** general event relationship plus three detailed diagrams.
- **Implementation:** modular monolith and API contracts; implementation remains out of scope.
- **Deployment:** current/proposed Browser, Frontend/API and PostgreSQL; deferred scheduler/queue/worker/runtime.
- **Data:** inventory, predictions, alerts, users, experiments and models.

This is a partial 4+1 delivery: logic, processes, deployment and scenarios are
provided; implementation/development/data physicalization are pending or merely
referenced.

## 5. Canonical naming

`RevisionAlerta` is the current name for human transition history. The historical
naming correspondence is retained only in the [migration note](notes/alerta-revision-migracion.md)
and does not define current API, diagrams or models.

## 6. Status

Follow-up 3 and its SVG views are proposals for planning. Approval, production
availability, measured quality and real broker/worker/SALMI integration remain
unclaimed.
