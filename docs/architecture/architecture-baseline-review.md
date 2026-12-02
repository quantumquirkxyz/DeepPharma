# Architectural Baseline Review

**Status:** Propuesta conceptual para planificación; no baseline aprobada ni producción.

## Correspondence

| Element | Document | Status |
|---|---|---|
| Style | `ADR-001-monolito-modular-en-capas.md` | Accepted decision; conceptual mapping |
| SALMI/source boundary | `ADR-004-salmi-adaptable.md` | Accepted boundary; simulated adapter |
| Jobs | `ADR-005-jobs-y-evaluacion-asincrona.md` | MVP synchronous; worker/queue deferred |
| Fallback | `ADR-024-fallback-auditable-ml.md` | Approved/configured fallback only |
| Alert transitions | `ADR-018-maquina-estados-alertas.md` | Valid/invalid mutation rule |

## Verified views

- logic, processes, deployment and data views for Follow-up 3;
- quality scenarios and traceability additions;
- PlantUML sources and SVG outputs compiled with the pinned command.

## Architectural gaps

- implementation of job and transition contracts;
- physical scope authorization, retention and API pagination;
- approved source/model contracts and operational evidence;
- worker, scheduler, queue, runtime, broker and production notifications.

The remaining items are open decisions or implementation work, not silent
assumptions and not authorization to claim production compliance.
