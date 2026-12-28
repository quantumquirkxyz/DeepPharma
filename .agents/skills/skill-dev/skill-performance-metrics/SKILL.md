---
name: "skill-performance-metrics"
category: "skill-dev"
maturity: "stable"
version: "1"
description: "Summarize Skill execution duration, success rate, and available run evidence — use when measuring Skill performance from logs and records."
license: "MIT"
capabilities:
  - apply skill performance metrics methods within explicit skill-dev boundaries
  - analyze summarize skill execution duration, success rate, and available run evidence — use when measuring skill performance from logs and records with assumptions, constraints, and failure modes
  - produce and validate a skill-dev artifact with evidence, decisions, and next steps
outputs: "sample count, explicit duration availability, average duration, success rate, and cognitive-complexity estimates."
sideEffects: []
dependencies: []
stopCondition: "Summarize Skill execution duration, success rate, and available run evidence complete; artifact saved; completion criteria checked."
risk: "low"
trustTier: "1"
maxIterations: "6"
promptVersion: "2.0"
artifactType: "skill-dev"
modelTier: "reasoning"
evaluators: ["behavioral", "regression"]
fixturesPath: tests/skill-output-migration-routing-skill-dev.test.mjs
diataxis: "how-to"
tags: ["skill-dev"]
compatibility: []
approvalRequired: "false"
approvalFor: []
---

## Invocation

- Use when: The task creates, audits, evaluates, optimizes, or composes skills and projections.
- Do not use when: The user wants a domain task performed rather than the skill system changed.
- First action: Inspect canonical source, registry, fixtures, lockfile, and generated views before editing.
- Delegation: Use separate author, evaluator, security, and projection checks with disjoint ownership.
- Evidence: return the declared artifact, validation result, blockers, and next consumer; never claim execution that did not occur.

## Contract

- Input: an execution-record directory.
- Output: sample count, explicit duration availability, average duration, success rate, and cognitive-complexity estimates.
- Scope: report only available evidence; missing duration data is not zero.
- Rule: report only available evidence; missing duration data is not zero.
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

Emit `SkillPerformanceMetricsArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/skill-performance-metrics/{identifier}.json`
- Markdown view: same filename with `.md` extension


# Skill Performance Metrics


## Rules

- Rule: report sample size before averages or rates.
- Rule: separate missing duration data from zero-duration executions.
- Rule: group results by Skill, status, and tool where the records allow it.
- Rule: do not infer quality from speed alone.

## Completion

- the skill's completion criteria are explicitly checked
- the artifact is saved and validated
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off
---
@include .agents/skills/platform/contract-base.xml

## 2026 Controls

- Eval-first metrics declare authority, semantic diff, policy severity, baselines, sample plan, and acceptance thresholds before collection.
- Measure correctness, latency, cost, refusal/non-action, side effects, and flaky/replay stability; protect learner safety and redact sensitive data.
- Use adversarial and mutation/property fixtures to detect metric gaming, provenance/signature drift, generated-view mismatch, and selection bias.
- Default read-only and least agency; approval is required for instrumented writes. Stop on missing provenance, non-reproducible results, or unsafe optimization.
 