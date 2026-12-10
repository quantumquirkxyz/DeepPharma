# DeepPharma Documentation

This is the documentation index for the open-source experimental software
project. It directs maintainers, contributors and agents to the correct source
without duplicating specialized documents.

**Complete inventory:** [`documentation-manifest.json`](documentation-manifest.json)
**Ordering audit and decisions:** [`engineering/documentation-audit.md`](engineering/documentation-audit.md)

## Recommended path

| Need | Read first | Then |
|---|---|---|
| Understand the problem and actors | [`CONTEXT.md`](../CONTEXT.md) | [`requirements/actors-and-goals.md`](requirements/actors-and-goals.md) |
| Review requirements | [`requirements/README.md`](requirements/README.md) | Requirements, rules, cases, and traceability |
| Review OO analysis | [`analysis/`](analysis/) | VOPC and responsibilities |
| Review UML realizations | [`design/`](design/) | Editable and compiled diagrams |
| Review architecture | [`architecture/README.md`](architecture/README.md) | RUP document and views |
| Review decisions | [`adr/README.md`](adr/README.md) | Canonical ADRs |
| Review quality | [`quality/README.md`](quality/README.md) | Plan, catalog, and evidence |
| Implement afterward | [`spec/`](spec/) | Plan, tasks, and technical contracts |

## Documentation Map

| Area | Purpose | Status | Consumer |
|---|---|---|---|
| `requirements/` | Actors, requirements, rules, cases, scenarios, and traceability | Proposed baseline | Analysis/design |
| `analysis/` | BCE, VOPC, audits, and responsibilities | Under refinement | Design |
| `design/` | UML diagrams and realizations | Under refinement | Architecture/implementation |
| `architecture/` | Implemented local baseline, views, quality, and risks | Experimental baseline | Design/implementation |
| `adr/` | Architectural decisions with alternatives | Canonical | Team/agents |
| `quality/` | Test strategy, catalog, and evidence | Proposed | QA/implementation |
| `implementation/` | Technical contracts and boundaries | Implementation baseline | Implementation |
| `spec/` | Constitution, specification, plan, and SDD tasks | Implementation draft | Implementation |
| `engineering/` | Gates, consistency, and repository governance | Active | Agents/team |
| `security/` | Security, privacy, and threats | Proposed | Architecture/operations |
| `operations/` | Deployment, observability, and recovery | Local baseline verified; production controls pending | Implementation/operations |

## Documentation rules

1. A document declares its version, status, source, scope, and consumer when
   that information is relevant.
2. `Proposal`, `Draft`, or `Pending` describes document maturity; it is not a
   claim that the software is ready for production or clinical use.
3. Every stable technical decision must live in an ADR.
4. Every compliance or security claim must have verifiable evidence.
5. Requirement changes update affected cases, scenarios, traceability,
   design, architecture, and tests.
6. Secrets, restricted data and credentials are not stored.
7. Use synthetic, public or explicitly authorised data only, and label synthetic
   fixtures clearly.
8. The SALMI boundary is simulated/future only; no clinical decision is made by
   this software.

## Validation gates

- **Refinement:** no critical conflicts or undocumented decisions remain.
- **Tracker:** a Spec Issue is published, followed by derived tickets.
- **Implementation:** each ticket has criteria and evidence.
- **Closure:** code, documentation, tests, and evidence match.

Engineering status is maintained in
[`engineering/refinement-baseline.md`](engineering/refinement-baseline.md) and in
the `.reports/` reports.
