# Academic follow-up plan

**Version:** 0.2
**Status:** Seguimiento 3 establecido como vistas arquitectónicas

## Follow-up 1 - Use cases and scenarios

### Objective
Refine functional requirements and expected observable behavior.

### Deliverables
- Problem, actors, goals, use-case model, specifications, flows, scenarios, quality scenarios, prototypes, and traceability.

### Exit gate
Actors are external, use cases express value goals, flows are numbered, and no contradictions exist between requirements, use cases, and scenarios.

## Follow-up 2 - Interaction diagrams

### Objective
Realize selected scenarios through object-oriented analysis and design.

### Deliverables
- Selected use case and scenarios.
- `Boundary`, `Control`, `Entity`, service, and repository classes.
- Sequence, communication, design-class, and participating-classes views.
- Responsibility and message traceability.

### Exit gate
Messages have receivers and responsibilities, diagrams realize the same scenario, and entities do not coordinate other entities directly.

## Follow-up 3 - Architecture views

### Objective
Advance the RUP/4+1 architecture through logical, deployment, and process views, using selected scenarios as architectural tracers and identifying applicable patterns.

### Deliverables
- Logical view with layers, modules, ports, and adapters.
- Deployment view with logical nodes and physical-node distinction.
- Process view with concurrency, failures, and scenario flows.
- Pattern-to-scenario rationale and limits.
- Scenario-to-architecture consistency matrix.
- Risks, pending decisions, scope, and references.

### Exit gate
- `CU-03`, `ESC-CU04-01`, and `ESC-CU04-02` are explicit architectural tracers.
- Logical, deployment, and process views do not conflate responsibilities.
- Proposed nodes and integrations are not presented as implemented or measured.
- Architecture links and traceability are valid.

## Testing after Follow-up 3

The previously planned testing material is retained as a later follow-up or appendix. Test design must reference stable requirement and scenario IDs; designed cases are not execution evidence, and no result may be fabricated.

## Dependencies

```text
Sources -> Requirements -> Follow-up 1 -> Follow-up 2 -> Follow-up 3 (architecture) -> Testing appendix/follow-up
```

The process is iterative: later feedback or a requirements change may reopen a follow-up and require dependent artifacts to be updated.
