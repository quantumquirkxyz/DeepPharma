# Academic follow-up plan

**Version:** 0.1
**Status:** Initial plan based on the registered academic sources

## Follow-up 1 — Use cases and scenarios

### Objective

Refine the functional requirements and describe the expected system behavior.

### Deliverables

- Problem statement.
- Product positioning.
- Actors and goals.
- Use-case model.
- At least six use-case specifications.
- Basic flows.
- Alternate flows.
- Exception flows.
- Preconditions and postconditions where necessary.
- Main, alternate, and critical scenarios.
- Quality scenarios.
- Prototypes.
- Traceability matrix.

### Exit gate

- Actors are outside the system boundary.
- Use cases represent value goals.
- Flows are numbered and verifiable.
- No contradictions exist between requirements, use cases, and scenarios.

## Follow-up 2 — Interaction diagrams

### Objective

Realize selected scenarios through object-oriented analysis and design.

### Deliverables

- Selected use case.
- At least two scenarios.
- `Boundary`, `Control`, and `Entity` classes.
- VOPC or participating-classes view.
- At least two sequence diagrams.
- At least two collaboration/communication diagrams.
- At least two design-class diagrams.
- Responsibilities and operations.
- Correspondence between sequence and collaboration.

### Exit gate

- Each message has a receiver and a responsibility.
- Interactions correspond to the scenario.
- Sequence and collaboration represent the same behavior.
- Design classes support the modeled operations.
- Diagrams comply with UML 2.5.1 and the project's graphical convention.

## Follow-up 3 — Test cases

### Objective

Verify requirements through test cases designed before and during implementation.

### Deliverables

- Testing strategy.
- Functional test cases.
- Quality test cases.
- Black-box and white-box techniques, as appropriate.
- Unit, integration, validation, and regression tests, as in scope.
- Evidence and results.
- Associated defects.
- Test traceability matrix.

### Exit gate

- Each test references a requirement or scenario.
- Each reported result was executed.
- Defects are recorded.
- Limitations are documented.
- Traceability is up to date.

## Dependencies

```text
Sources → Requirements → Follow-up 1 → Follow-up 2 → Follow-up 3
```

The process is iterative: a later defect or change may reopen a follow-up and
require its dependent artifacts to be updated.
