---
name: "skill-testing-framework"
category: "skill-dev"
maturity: "stable"
version: "1"
description: "Validate Skill structure, contracts, dependencies, anti-patterns, and isolated execution — use when checking a Skill before promotion."
license: "MIT"
capabilities:
  - apply skill testing framework methods within explicit skill-dev boundaries
  - analyze validate skill structure, contracts, dependencies, anti-patterns, and isolated execution — use when checking a skill before promotion with assumptions, constraints, and failure modes
  - produce and validate a skill-dev artifact with evidence, decisions, and next steps
outputs: "structural findings and, for sandbox Skills, execution evidence and a promotion recommendation."
sideEffects:
  - write-files
dependencies: []
stopCondition: "Validate Skill structure, contracts, dependencies, anti-patterns, and isolated execution complete; artifact saved; completion criteria checked."
risk: "low"
trustTier: "1"
maxIterations: "6"
promptVersion: "2.0"
artifactType: "test-strategy"
modelTier: "reasoning"
evaluators: ["behavioral", "regression"]
fixturesPath: tests/skill-output-migration-routing-skill-dev.test.mjs
diataxis: "how-to"
tags: ["skill-dev"]
compatibility: []
approvalRequired: "true"
approvalFor:
  - write-files
---

## Invocation

- Use when: The task creates, audits, evaluates, optimizes, or composes skills and projections.
- Do not use when: The user wants a domain task performed rather than the skill system changed.
- First action: Inspect canonical source, registry, fixtures, lockfile, and generated views before editing.
- Delegation: Use separate author, evaluator, security, and projection checks with disjoint ownership.
- Evidence: return the declared artifact, validation result, blockers, and next consumer; never claim execution that did not occur.

## Contract

- Input: a Skill path and optional sandbox execution request.
- Output: structural findings and, for sandbox Skills, execution evidence and a promotion recommendation.
- Scope: use existing repository validators; do not silently mutate canonical Skills.
- Rule: use existing repository validators; do not silently mutate canonical Skills.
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

Emit `SkillTestingFrameworkArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/skill-testing-framework/{identifier}.json`
- Markdown view: same filename with `.md` extension


# Skill Testing Framework


## Rules

- Rule: run structural validation before behavioral or sandbox validation.
- Rule: treat placeholder bodies and generic outputs as quality risks even when schemas pass.
- Rule: preserve validator output as evidence, but add human interpretation for impact.
- Rule: do not promote a Skill when dependencies, side effects, or stop condition are ambiguous.

## Completion

- the skill's completion criteria are explicitly checked
- the artifact is saved and validated
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off
- no approval is required for test writes: the framework only writes sandbox and fixture files inside the repository, reversible via git
---
@include .agents/skills/platform/contract-base.xml

## 2026 Security Controls (P0/P1)

- Test least agency, sandbox boundaries, prompt/tool injection, confused deputy, secret/PII redaction, and undeclared side effects as first-class contract properties.
- Require positive, refusal/non-action, boundary, mutation, adversarial, rollback, and cleanup fixtures. Fixtures must prove no action occurred, not merely that an error was returned.
- Calibrate evaluators against labeled examples, inter-rater disagreement, false-allow/false-refuse rates, and a fixed regression set; preserve evaluator version and evidence.
- Inputs declare skill, fixture authority, tools, trust boundary, approval context, and data classification. Outputs include per-test evidence, mutations, redaction proof, provenance, residual unknowns, and promotion verdict.
- Stop on missing negative tests, evaluator drift, leaked sensitive data, unexplained mutation, unverifiable provenance, or cleanup failure.
 