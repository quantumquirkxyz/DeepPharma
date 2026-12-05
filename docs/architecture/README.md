# Architecture

This directory documents a **propuesta conceptual para planificación**, not an
approved baseline or production architecture. The candidate is a layered modular
monolith with ports and adapters, including a model-storage port.

The RUP/4+1 partial delivery contains logic, process, deployment and quality
scenarios. Implementation, development and physical data decisions remain out of
scope or are referenced as pending work. Current diagrams and data contracts use
`RevisionAlerta` only; historical naming is isolated in the [migration note](notes/alerta-revision-migracion.md).

- [Architecture document](architecture-document.md)
- [Follow-up 3](../follow-ups/seguimiento-3-vistas-arquitectura.md)
- [Editable views](views/)
- [Logical data model](data-model.md)
- [Quality scenarios](quality-scenarios.md)
- [Architectural risks](architecture-risks.md)
