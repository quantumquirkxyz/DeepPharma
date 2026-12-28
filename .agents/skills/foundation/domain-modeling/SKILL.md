---
name: "domain-modeling"
category: "foundation"
maturity: "stable"
version: "1"
description: "Build and sharpen a project's domain model. Record the execution traceId and link the artifact to the originating issue for review replay. Use when the user wants to pin down domain terminology or a ubiquitous language boundary."
license: "MIT"
capabilities:
  - apply domain modeling methods within explicit foundation boundaries
  - analyze build and sharpen a project's domain model. record the execution traceid and link the artifact to the originating issue for review replay. use when the user wants to pin down domain terminology or a ubiquitous language boundary with assumptions, constraints, and failure modes
  - produce and validate a foundation artifact with evidence, decisions, and next steps
inputs:
  - type: object
    description: Domain context, existing terminology, business rules, and stakeholder constraints.
outputs:
  - type: object
    description: Domain model artifact with entities, value objects, aggregates, and ubiquitous language glossary.
sideEffects: ["write-files", "write-docs"]
dependencies: []
stopCondition: "Build and sharpen a project's domain model complete; artifact saved; completion criteria checked."
risk: "medium"
trustTier: "3"
maxIterations: "6"
promptVersion: "2.0"
artifactType: "DesignArtifact"
modelTier: "reasoning"
evaluators: ["behavioral", "regression"]
fixturesPath: .agents/skills/platform/fixtures/behavioral/domain-modeling.json
diataxis: "how-to"
tags: ["foundation"]
compatibility: []
approvalRequired: "true"
approvalFor: ["write-files", "write-docs"]
---

## Invocation

- Use when: The task concerns agent context, memory, composition, observability, schemas, or portable foundations.
- Do not use when: The task is a domain implementation better handled by a specialist category.
- First action: Declare context sources, budget, authority, lifecycle state, and artifact contract.
- Delegation: Delegate independent design or verification only with typed handoffs and bounded context.
- Evidence: return the declared artifact, validation result, blockers, and next consumer; never claim execution that did not occur.

## Normative Rules

- Emit a `DesignArtifact` validated against `schemas/software-engineering/design-artifact.schema.json`; place the domain model, resolved terms, scenarios, and ADR-ready decisions in `payload`.
- Require a fixed point, source requirements digest, quality-attribute scenarios, risks, owner, next consumer, and verification plan before handoff.
- Consume architecture context when supplied and record any architecture/design mismatch as a blocker; do not silently invent a compatible design.
- An unresolved domain tradeoff blocks readiness until alternatives and the decision rationale are recorded.
- If no domain design is applicable, emit `payload.notApplicable: true` with rationale and an explicit approval in `approvals`; omission is not a valid path.
- Do not claim certification or compliance from a validated artifact.

## Contract

- Input: one overloaded or uncertain term, the current codebase context, and the existing glossary.
- Output: one resolved term, or one ADR-ready decision with the glossary updated to match.
- Artifact: `DesignArtifact` envelope from `schemas/software-engineering/design-artifact.schema.json`, with domain model content in `payload` and requirements/architecture provenance in `sourceDigests`.
- Fixed point: freeze the repository revision, CONTEXT/CONTEXT-MAP and relevant ADR revisions, plus their digests, before changing local files.
- Handoff: include `schemaVersion`, `artifactType`, `artifactId`, `operationId`, `fixedPoint`, source digests, owner, next consumer, approvals, blockers, risks, and verification evidence; local CONTEXT/ADR and artifact writes stay inside the declared repository boundary.
- Scope: stay within the skill's declared boundaries; do not broaden without explicit direction.
- Rule: documented standards override defaults; explicit project rules take precedence.
- Rule: if blocked by missing context or dependencies, surface the blocker before proceeding.

## Provenance

| Question | Answer |
|---|---|
| What is the source of truth? | The user's request, originating spec/issue, and the skill's declared outputs |
| What is in scope? | Work covered by the skill's acceptance criteria and completion rules |
| What is explicitly out of scope? | Files, behaviors, and decisions outside the skill's declared boundary |
| Who or what consumes this artifact afterward? | The next skill in the workflow or the user |
| What evidence proves it is done? | Completion criteria met, artifact saved, validation passed |
| What risk remains? | Subjective judgment calls, missing context, or external dependency failures


## Artifact

Emit `DomainModelingArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/domain-modeling/{identifier}.json`
- Markdown view: same filename with `.md` extension


# Domain Modeling

Actively build and sharpen the project's domain model as you design. This is the *active* discipline — challenging terms, inventing edge-case scenarios, and writing the glossary and decisions down the moment they crystallise. (Merely *reading* `CONTEXT.md` for vocabulary is not this skill — that's a one-line habit any skill can do. This skill is for when you're changing the model, not just consuming it.)


## File structure

Most repos have a single context:

```
/
├── CONTEXT.md
├── docs/
│   └── adr/
│       ├── 0001-event-sourced-orders.md
│       └── 0002-postgres-for-write-model.md
└── src/
```

If a `CONTEXT-MAP.md` exists at the root, the repo has multiple contexts. The map points to where each one lives:

```
/
├── CONTEXT-MAP.md
├── docs/
│   └── adr/                          ← system-wide decisions
├── src/
│   ├── ordering/
│   │   ├── CONTEXT.md
│   │   └── docs/adr/                 ← context-specific decisions
│   └── billing/
│       ├── CONTEXT.md
│       └── docs/adr/
```

Create files lazily — only when you have something to write. If no `CONTEXT.md` exists, create one when the first term is resolved. If no `docs/adr/` exists, create it when the first ADR is needed.

## During the session

### Challenge against the glossary

When the user uses a term that conflicts with the existing language in `CONTEXT.md`, call it out immediately. "Your glossary defines 'cancellation' as X, but you seem to mean Y — which is it?"

### Sharpen fuzzy language

When the user uses vague or overloaded terms, propose a precise canonical term. "You're saying 'account' — do you mean the Customer or the User? Those are different things."

### Discuss concrete scenarios

When domain relationships are being discussed, stress-test them with specific scenarios. Invent scenarios that probe edge cases and force the user to be precise about the boundaries between concepts.

### Cross-reference with code

When the user states how something works, check whether the code agrees. If you find a contradiction, surface it: "Your code cancels entire Orders, but you just said partial cancellation is possible — which is right?"

### Update CONTEXT.md inline

When a term is resolved, update `CONTEXT.md` right there. Don't batch these up — capture them as they happen. Use the format in [CONTEXT-FORMAT.md](./CONTEXT-FORMAT.md).

`CONTEXT.md` should be totally devoid of implementation details. Do not treat `CONTEXT.md` as a spec, a scratch pad, or a repository for implementation decisions. It is a glossary and nothing else.

### Offer ADRs sparingly

Only offer to create an ADR when all three are true:

1. **Hard to reverse** — the cost of changing your mind later is meaningful
2. **Surprising without context** — a future reader will wonder "why did they do it this way?"
3. **The result of a real trade-off** — there were genuine alternatives and you picked one for specific reasons

If any of the three is missing, skip the ADR. Use the format in [ADR-FORMAT.md](./ADR-FORMAT.md).

## Completion

- the skill's completion criteria are explicitly checked
- the artifact is saved and validated
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off
- the fixed point, requirements digest, quality-attribute scenarios, risks, owner, next consumer, and verification plan are present
---
@include .agents/skills/platform/contract-base.xml
 