---
name: "docs-knowledge-base"
category: "docs"
maturity: "stable"
version: "1"
description: "Maintain a repository knowledge base — glossary, durable references, indexed guidance, and consumer-oriented navigation — with explicit update rules."
license: "MIT"
capabilities:
  - apply docs knowledge base methods within explicit docs boundaries
  - analyze maintain a repository knowledge base — glossary, durable references, indexed guidance, and consumer-oriented navigation — with explicit update rules with assumptions, constraints, and failure modes
  - produce and validate a docs artifact with evidence, decisions, and next steps
outputs: "information architecture, index entries, glossary rules, and maintenance plan."
sideEffects: []
dependencies: []
stopCondition: "Knowledge-base entries are findable, scoped, owned, and linked to durable sources."
risk: "low"
trustTier: "1"
maxIterations: "6"
promptVersion: "2.0"
artifactType: "adr"
modelTier: "reasoning"
evaluators: ["behavioral", "regression"]
fixturesPath: ".agents/skills/platform/fixtures/behavioral/docs-knowledge-base.json"
diataxis: "how-to"
tags: ["docs"]
compatibility: []
approvalRequired: "false"
approvalFor: []
---

## Contract

- Input: existing docs, target audiences, repeated questions, and source-of-truth locations.
- Output: information architecture, index entries, glossary rules, and maintenance plan.
- Scope: link to source material rather than duplicating details that will drift quickly.
- Rule: link to source material rather than duplicating details that will drift quickly.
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

Emit `DocsKnowledgeBaseArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/docs-knowledge-base/{identifier}.json`
- Markdown view: same filename with `.md` extension


# docs-knowledge-base

Use this skill when building or maintaining a repository knowledge base, glossary, handbook, or indexed guidance set that multiple agents or contributors rely on.


## Rules

- Rule: define the consumer of each knowledge-base entry.
- Rule: prefer durable references over copied snapshots when the source changes often.
- Rule: mark ownership and review cadence for pages that guide operational behavior.
- Rule: keep glossary terms precise and avoid competing definitions.
- Rule: remove or retire stale navigation instead of leaving misleading paths.

## Steps

1. Identify recurring questions and the audiences that ask them.
2. Map current docs, source systems, and known stale entries.
3. Define navigation: index, glossary, topic pages, and task-oriented entry points.
4. Decide which content should be canonical, linked, summarized, or retired.
5. Add maintenance rules for owners, review cadence, and drift triggers.
6. Validate the structure by tracing common lookup paths.

## Completion

- the skill's completion criteria are explicitly checked
- the artifact is saved and validated
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off

## Freshness, Provenance, and Validation

- Emit a manifest with page IDs, owner, audience, canonical source, source/ref digest, last-reviewed timestamp, review cadence, license, provenance, and redaction policy.
- Run deterministic link, anchor, example, glossary-collision, navigation, and accessibility checks. Negative fixtures cover dead links, stale pages, duplicate terms, missing owners, inaccessible examples, and unsafe secrets; unavailable checks are `NOT-RUN`.
- Maintain an evidence ledger for each navigation claim and source relationship. Property tests verify every indexed page is reachable and every canonical term has one definition; mutation tests remove links or owners to prove checks fail.
- Redact credentials, personal data, and private URLs from snapshots and examples; preserve only evidence needed to maintain the knowledge base.
---
@include .agents/skills/platform/contract-base.xml
## Invocation

- Use when: The request materially matches this docs skill's declared capability and requires its procedure or artifact.
- Do not use when: The request is only adjacent, asks for a different artifact, or lacks the context required by this skill.
- First action: State the matched objective, inspect declared inputs, and report missing context before acting.
- Delegation: Delegate only bounded independent work with an explicit output, scope, and verification contract.
- Evidence: return the declared artifact, validation result, blockers, and next consumer; never claim execution that did not occur.

## Evidence

- Confirm that the docs-knowledge-base result satisfies its declared output contract and record the checks, assumptions, blockers, and residual risks that support completion.
- Preserve evidence for the docs-knowledge-base workflow so a later agent can verify the result without relying on an unstated inference.
 