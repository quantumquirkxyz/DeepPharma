---
name: "cms-architecture"
category: "cms"
maturity: "stable"
version: "1"
description: "Design content management systems — content models, editorial workflows, publishing pipelines, localization — with schema evolution and multi-channel delivery."
license: "MIT"
capabilities:
  - apply cms architecture methods within explicit cms boundaries
  - analyze design content management systems — content models, editorial workflows, publishing pipelines, localization — with schema evolution and multi-channel delivery with assumptions, constraints, and failure modes
  - produce and validate a cms artifact with evidence, decisions, and next steps
outputs: "cms artifact containing the scoped result, supporting evidence, validation status, and residual risks required by this skill's contract."
sideEffects: []
dependencies: []
stopCondition: "Design content management systems complete; artifact saved; completion criteria checked."
risk: "low"
trustTier: "1"
maxIterations: "6"
promptVersion: "2.0"
artifactType: "cms"
modelTier: "reasoning"
evaluators: ["behavioral", "regression"]
fixturesPath: tests/skill-output-migration-auxiliary-cms-compilers-cs-db.test.mjs
diataxis: "how-to"
tags: ["cms"]
compatibility: []
approvalRequired: "false"
approvalFor: []
---

## Contract

- Input: skill invocation with the user's request and available context.
- Output: a structured artifact or guidance aligned to the skill's declared outputs.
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

Emit `CmsArchitectureArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/cms-architecture/{identifier}.json`
- Markdown view: same filename with `.md` extension


# cms-architecture

Design content management systems — content models, editorial workflows, publishing pipelines, localization — with schema evolution and multi-channel delivery.

## Goals
- Define content models that are reusable across channels
- Plan editorial workflows with roles and approval states
- Design multi-language and multi-site architecture
- Ensure content portability and schema versioning


## Content Model Patterns

| Pattern | Use case | Example |
|---|---|---|
| Page | Static, hierarchical | Marketing sites |
| Article | Time-based, rich media | Blogs, news |
| Product | Structured, transactional | E-commerce |
| Component | Reusable, composable | Design systems |
| Taxononomy | Classification | Categories, tags |

## Steps

1. **Audit content** — existing content types, volume, reuse patterns
2. **Define content model** — entities, fields, relationships
3. **Design workflow** — draft → review → approved → published
4. **Plan localization** — language variants, fallback, RTL
5. **Choose CMS architecture** — headless (API), coupled, hybrid
6. **Design delivery API** — query, filter, personalize
7. **Plan migration** — content mapping, transformation scripts

## Rules

- Rule: model content for reuse and governance before page rendering.
- Rule: keep editorial workflow, access control, and publishing pipeline explicit.
- Rule: plan schema evolution and migration paths before locking field names.
- Rule: include localization, preview, rollback, and scheduled publishing needs when relevant.
- Rule: define API delivery contracts separately from authoring UI behavior.

## References
- `../backend/backend-architecture/SKILL.md` — API design
- `../../frontend/frontend-design/SKILL.md` — content rendering
- `../../data/data-etl-pipeline/SKILL.md` — content migration

## Completion

- the skill's completion criteria are explicitly checked
- the artifact is saved and validated
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off
---
## Schema And Delivery Contract

- Define canonical schemas with identifiers, ownership, required/optional fields, validation, references, locale variants, version, migration, deprecation, and compatibility policy.
- Model the full content lifecycle (draft, review, approved, scheduled, published, superseded, archived, deleted/restored) and state which transitions are transactional, auditable, idempotent, and reversible.
- Specify preview as an isolated read model with draft-aware caching, authorization, noindex/no-store policy, environment parity, and explicit stale-preview behavior.
- Threat-model API and authoring boundaries: tenant isolation, authorization, webhook signing/replay, untrusted rich text/media, SSRF, secrets, and cache poisoning. Hand off permission decisions to `cms-access-control`, editorial governance to `cms-content-strategy`, and locale behavior to `localization`.
@include .agents/skills/platform/contract-base.xml
## Invocation

- Use when: The request materially matches this cms skill's declared capability and requires its procedure or artifact.
- Do not use when: The request is only adjacent, asks for a different artifact, or lacks the context required by this skill.
- First action: State the matched objective, inspect declared inputs, and report missing context before acting.
- Delegation: Delegate only bounded independent work with an explicit output, scope, and verification contract.
- Evidence: return the declared artifact, validation result, blockers, and next consumer; never claim execution that did not occur.

## Evidence

- Confirm that the cms-architecture result satisfies its declared output contract and record the checks, assumptions, blockers, and residual risks that support completion.
- Preserve evidence for the cms-architecture workflow so a later agent can verify the result without relying on an unstated inference.
 