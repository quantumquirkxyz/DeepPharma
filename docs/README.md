# DeepPharma Documentation

This file is the level 0 manifesto: it directs students, instructors,
AI agents, and future implementers to the correct source without duplicating
the content of specialized documents.

**Complete inventory:** [`documentation-manifest.json`](documentation-manifest.json)
**Ordering audit and decisions:** [`engineering/documentation-audit.md`](engineering/documentation-audit.md)

## Recommended Path

| Need | Read first | Then |
|---|---|---|
| Understand academic authority | [`sources/source-register.md`](sources/source-register.md) | [`academic/knowledge-base.md`](academic/knowledge-base.md) |
| Review the assignment | [`academic/README.md`](academic/README.md) | [`follow-ups/README.md`](follow-ups/README.md) |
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
| `academic/` | Summarized academic authority and deliverables | Canonical for the course | Student/instructor/agent |
| `academic_docs/` | Original binary sources, organized without converting books | Local, ignored by Git | Academic reference |
| `follow-ups/` | Follow-ups 1, 2, and 3, editable sources, and artifacts | Reconstructed deliverables | Instructor/team |
| `sources/` | Hierarchy, IDs, and source register | Canonical | Everyone |
| `requirements/` | Actors, requirements, rules, cases, scenarios, and traceability | Proposed baseline | Analysis/design |
| `analysis/` | BCE, VOPC, audits, and responsibilities | Under refinement | Design |
| `design/` | UML diagrams and realizations | Under refinement | Architecture/implementation |
| `architecture/` | RUP proposal, implemented local baseline, views, quality, and risks | Proposal plus local baseline; institutional/production approval pending | Design/implementation |
| `adr/` | Architectural decisions with alternatives | Canonical | Team/agents |
| `quality/` | Test strategy, catalog, and evidence | Proposed | QA/implementation |
| `implementation/` | Technical contracts and boundaries | Separate from academic work | Implementation |
| `spec/` | Constitution, specification, plan, and SDD tasks | Implementation draft | Implementation |
| `engineering/` | Gates, consistency, and governance | Active | Agents/team |
| `security/` | Security, privacy, and threats | Proposed | Architecture/operations |
| `operations/` | Deployment, observability, and recovery | Local baseline verified; production controls pending | Implementation/operations |

## Documentation Rules

1. The rubric, assignment statement, and instructor instructions take precedence
   over technical proposals.
2. A document declares its version, status, source, scope, and consumer when
   that information is relevant.
3. `Proposal`, `Draft`, or `Pending` does not mean approved.
4. The academic assignment is conceptual; repository code is a separate
   initiative.
5. Every stable technical decision must live in an ADR.
6. Every compliance claim must have verifiable evidence.
7. Requirement changes update affected cases, scenarios, traceability,
   design, architecture, and tests.
8. Books and original sources are preserved in their original format; Markdown
   summaries are created only for navigation and operational knowledge.
9. Secrets, unauthorized institutional data, and modified copies of
   bibliographic sources are not stored.

## Gates

- **Academic:** deliverables and diagrams comply with the rubric and referenced
  theory.
- **Refinement:** no critical conflicts or undocumented decisions remain.
- **Baseline:** requirements, architecture, and quality have explicit approval.
- **Tracker:** a Spec Issue is published, followed by derived tickets.
- **Implementation:** each ticket has criteria and evidence.
- **Closure:** code, documentation, tests, and evidence match.

Engineering status is maintained in
[`engineering/refinement-baseline.md`](engineering/refinement-baseline.md) and in
the `.reports/` reports.
