---
name: "release-management"
category: "platform"
maturity: "stable"
version: "1"
description: "Plan the release train, CI handoff, and rollback posture for a project — so shipping stays controlled."
license: "MIT"
capabilities:
  - apply release management methods within explicit platform boundaries
  - analyze plan the release train, ci handoff, and rollback posture for a project — so shipping stays controlled with assumptions, constraints, and failure modes
  - produce and validate a platform artifact with evidence, decisions, and next steps
outputs: "release train guidance, CI handoff guidance, rollback posture, and a release decision record."
sideEffects: []
owner: release-manager
nextConsumer: deployment
dependencies: []
stopCondition: "Plan the release train, CI handoff, and rollback posture for a project complete; artifact saved; completion criteria checked."
risk: "low"
trustTier: "1"
maxIterations: "6"
promptVersion: "2.0"
artifactType: "platform"
modelTier: "router"
evaluators: ["behavioral", "regression"]
fixturesPath: ".agents/skills/platform/fixtures/behavioral/release-management.json"
diataxis: "how-to"
tags: ["platform"]
compatibility: []
approvalRequired: true
approvalFor: ["approve-release", "promote-release"]
---

## Invocation

- Use when: the request requires this platform capability or its declared operational procedure.
- Do not use when: the request belongs to a domain skill, asks for unrelated advice, or lacks the required operational context.
- First action: identify the target environment, inspect prerequisites, and state the safe execution boundary before changing state.
- Delegation: delegate only bounded diagnostics or verification with explicit scope, evidence, and rollback expectations.
- Evidence: return the changed artifact or diagnostic result, validation status, blockers, and next consumer; never claim execution that did not occur.

## Contract

- Input: release brief, delivery context, release-candidate provenance, owner, rollback, canary, and CI evidence.
- Output: release train guidance, CI handoff guidance, rollback posture, and a release decision record.
- Rule: `approvalRequired` is true for every release decision; an unapproved candidate cannot advance to deployment.
- Scope: stay within the skill's declared boundaries; do not broaden without explicit direction.
- Rule: documented standards override defaults; explicit project rules take precedence.
- Rule: if blocked by missing context or dependencies, surface the blocker before proceeding.
- Rule: release is a separate approved effect from commit, push, PR creation, merge, and issue closure; require exact reviewed commit SHA and all gates before release, and reconcile unknown results by operationId, branch, and SHA.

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

Emit `ReleaseManagementArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/release-management/{identifier}.json`
- Markdown view: same filename with `.md` extension


# Release Management

Use this skill when a project needs governance for getting changes into production without turning shipping into guesswork. It should define the release train, the CI handoff, approvals, and the conditions for backing out. It decides when a release may advance; `deployment` decides how the runtime promotion works.


## Steps

1. Identify the release cadence, change surface, release candidate, and provenance.
2. Define required CI gates, advisory checks, approvals, and the handoff into `deployment`.
3. Define freeze, emergency-release, rollback, and forward-fix authority.
4. Describe post-release verification, evidence retention, and the decision owner for each outcome.
5. Note coordination required across repositories, runtime, operators, or external dependencies.

## Completion

- the skill's completion criteria are explicitly checked
- the artifact is saved and validated
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off
---
@include .agents/skills/platform/contract-base.xml

## P0/P1 Release Controls

- A release candidate is immutable and must carry a signed artifact attestation, SBOM, and provenance tied to the reviewed commit and reproducible build inputs.
- Define approval boundaries for protected environments, including required roles, separation of duties, emergency-release authority, and evidence retention; automation cannot self-approve production.
- Gate advancement on changed-risk coverage and explicit canary evidence. Record promotion, abort, rollback, and post-rollback verification with the target digest and recovery signals.
- Treat flaky, skipped, and timed-out checks as unresolved risk. Allow only bounded retries and an expiring, owner-backed exception; do not label the release green on a timeout.
- Verify rollback in the target environment or a controlled rehearsal, including migration compatibility, feature-flag state, artifact signature, and health recovery.

## ReleaseCandidateArtifact Contract

A release candidate must explicitly identify `provenance`, `owner`, `rollback`, `canary`, `ciGates`, `approval`, and the reviewed fixed point. Missing or stale evidence is a blocker, not an advisory warning.

Emit a schema-valid `ReleaseCandidateArtifact` using `schemas/software-engineering/release-candidate-artifact.schema.json`, bound to the reviewed fixed point and source digests. Required evidence includes SBOM, VEX, provenance/attestation, named owner, approval, verification artifact, rollback plan and verification, canary/rollout evidence, and `nextConsumer: deployment`. Reject stale candidates, missing owner/approval, failed canaries, missing verification artifacts, or missing rollback verification; return the blocker to `ship-subissue`.

The mandatory chain is `ship-subissue -> release-management -> deployment -> observability/sre`. Release-management has no deployment side effects and must preserve approval boundaries.
