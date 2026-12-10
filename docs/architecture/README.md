# Architecture

This directory documents the **conceptual proposal used for planning** together
with its **implemented local baseline**. Neither is an approved institutional or
production architecture. The candidate and local implementation are a layered
modular monolith with ports and adapters, including a model-storage port.

The RUP/4+1 partial delivery contains logic, process, deployment and quality
scenarios. Implementation, development and physical data decisions remain out of
scope or are referenced as pending work. Current diagrams and data contracts use
`RevisionAlerta` only; historical naming is isolated in the [migration note](notes/alerta-revision-migracion.md).

- [Architecture document](architecture-document.md)
- [M3 specification and architecture handoff](m3-specification-and-architecture.md)
- [Promotion platform design record](promotion-platform.md)
- Las vistas históricas de entregables purgados no son fuentes vigentes; las
  vistas actuales se mantienen en `views/` y en los documentos de esta carpeta.
- [Editable views](views/)
- [Logical data model](data-model.md)
- [Quality scenarios](quality-scenarios.md)
- [Architectural risks](architecture-risks.md)
