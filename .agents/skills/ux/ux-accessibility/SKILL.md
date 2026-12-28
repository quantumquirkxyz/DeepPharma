---
name: "ux-accessibility"
category: "ux"
maturity: "stable"
version: "1"
description: "Design accessible UX — keyboard navigation, focus order, semantics, contrast, and assistive-technology support — with inclusive interaction patterns."
license: "MIT"
capabilities:
  - apply ux accessibility methods within explicit ux boundaries
  - analyze design accessible ux — keyboard navigation, focus order, semantics, contrast, and assistive-technology support — with inclusive interaction patterns with assumptions, constraints, and failure modes
  - produce and validate a ux artifact with evidence, decisions, and next steps
outputs: "flow-level accessibility guidance with barriers, interaction changes, and validation criteria."
sideEffects: []
dependencies: []
stopCondition: "Task-level accessibility barriers and flow-level remediations are explicit."
risk: "low"
trustTier: "1"
maxIterations: "6"
promptVersion: "2.0"
artifactType: "ux"
modelTier: "reasoning"
evaluators: ["behavioral", "regression"]
fixturesPath: tests/quality-warning-batch-b.json
diataxis: "how-to"
tags: ["ux"]
compatibility: []
approvalRequired: "false"
approvalFor: []
---

## Invocation

- Use when: The request materially matches this ux skill's declared capability and requires its procedure or artifact.
- Do not use when: The request is only adjacent, asks for a different artifact, or lacks the context required by this skill.
- First action: State the matched objective, inspect declared inputs, and report missing context before acting.
- Delegation: Delegate only bounded independent work with an explicit output, scope, and verification contract.
- Evidence: return the declared artifact, validation result, blockers, and next consumer; never claim execution that did not occur.

## Contract

- Input: user journey, tasks, states, constraints, and accessibility requirements or known barriers.
- Output: flow-level accessibility guidance with barriers, interaction changes, and validation criteria.
- Scope: evaluate whether users can complete the task, recover from errors, and understand state changes.
- Rule: evaluate whether users can complete the task, recover from errors, and understand state changes.
- Rule: documented standards override defaults; explicit project rules take precedence.
- Rule: if blocked by missing context or dependencies, surface the blocker before proceeding.

## Normative Rules

- Rule: evaluate WCAG 2.2 AA and applicable EN 301 549 requirements at task-flow level, mapping every claim to testable evidence.
- Rule: consent is specific, informed, revocable, and renewed when scope, data, recipient, or purpose changes; provide cancel and undo where possible.
- Rule: cover XR comfort, locomotion, hand/voice input, spatial audio, seated mode, and multimodal alternatives without assuming headset access.
- Rule: minimize privacy exposure in announcements, previews, logs, and shared displays; do not leak PII through accessibility output.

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

Emit `UxAccessibilityArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/ux-accessibility/{identifier}.json`
- Markdown view: same filename with `.md` extension


# ux-accessibility

Use this skill when reviewing or designing the accessibility of a user journey, not just individual UI components.


## Rules

- Rule: inspect the whole task path, including setup, errors, loading, confirmation, and recovery.
- Rule: preserve multiple input modes: keyboard, touch, pointer, voice, and assistive technology where relevant.
- Rule: make state changes perceivable without relying on color, motion, or spatial memory alone.
- Rule: include cognitive load, reading clarity, timing pressure, and error prevention.
- Rule: define validation in terms of task completion, not only individual WCAG checks.
- Rule: include reduced motion, zoom/reflow, contrast, focus restoration, screen-reader announcements, timing extensions, and error recovery.

## Adversarial Fixtures and Stop Conditions

- Fixtures: keyboard/screen-reader replay, 400% zoom, reduced motion, voice-only, XR seated/no-hand-tracking, consent revocation, and PII in live-region text.
- Stop on a critical task blocker, trapped focus, missing modality equivalent, unconsented exposure, or unverifiable WCAG claim; report blocked.

## Steps

1. Map the journey from entry point to completion and recovery.
2. Identify users, assistive technologies, input modes, and environmental constraints.
3. Review navigation, focus order, labels, feedback, errors, timing, and confirmation.
4. Rank barriers by task impact and likelihood.
5. Recommend flow, content, and component changes.
6. Define validation tasks and acceptance criteria.

## Completion

- the skill's completion criteria are explicitly checked
- the artifact is saved and validated
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off
---
@include .agents/skills/platform/contract-base.xml

