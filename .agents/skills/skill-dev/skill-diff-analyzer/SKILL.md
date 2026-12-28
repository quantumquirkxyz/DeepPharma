---
name: "skill-diff-analyzer"
category: "skill-dev"
maturity: "stable"
version: "1"
description: "Compare Skill versions and explain contract, dependency, and behavior impact — use when assessing changes between two Skills."
license: "MIT"
capabilities:
  - apply skill diff analyzer methods within explicit skill-dev boundaries
  - analyze compare skill versions and explain contract, dependency, and behavior impact — use when assessing changes between two skills with assumptions, constraints, and failure modes
  - produce and validate a skill-dev artifact with evidence, decisions, and next steps
outputs: "frontmatter changes, content additions/removals, dependency impact, and review recommendation."
sideEffects: []
dependencies: []
stopCondition: "Compare Skill versions and explain contract, dependency, and behavior impact complete; artifact saved; completion criteria checked."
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

- Input: two readable `SKILL.md` files.
- Output: frontmatter changes, content additions/removals, dependency impact, and review recommendation.
- Scope: compare files without editing either version.
- Rule: compare files without editing either version.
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

Emit `SkillDiffAnalyzerArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/skill-diff-analyzer/{identifier}.json`
- Markdown view: same filename with `.md` extension


# Skill Diff Analyzer


## Rules

- Rule: compare frontmatter, contract, rules, steps, references, and side-effect policy separately.
- Rule: treat risk, trust tier, dependencies, outputs, and stop condition changes as behavior changes.
- Rule: distinguish editorial expansion from routing or execution drift.
- Rule: recommend review when a change broadens authority or changes external side effects.

## Completion

- the skill's completion criteria are explicitly checked
- the artifact is saved and validated
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off
---
@include .agents/skills/platform/contract-base.xml

## 2026 Controls

- Eval-first comparison declares baseline, semantic equivalence rules, policy severity, authority, provenance/signatures, and expected changed/unknown classes.
- Prefer semantic diff over textual diff; verify generated views and source hashes, and preserve exact evidence for every finding.
- Use adversarial, mutation, property, and flaky/replay fixtures for renamed, reordered, injected, deleted, and partially generated content; apply routing anti-gaming checks.
- Operate read-only by default. Approval is required for annotations or writes; stop on unverifiable provenance, ambiguous pairing, or unexplained mutation.
 