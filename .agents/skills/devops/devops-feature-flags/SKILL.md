---
name: "devops-feature-flags"
category: "devops"
maturity: "stable"
version: "1"
description: "Design feature flag systems — gradual rollouts, A/B experiments, kill switches, targeting rules — with lifecycle management and operational runbooks."
license: "MIT"
capabilities:
  - apply devops feature flags methods within explicit devops boundaries
  - analyze design feature flag systems — gradual rollouts, a/b experiments, kill switches, targeting rules — with lifecycle management and operational runbooks with assumptions, constraints, and failure modes
  - produce and validate a devops artifact with evidence, decisions, and next steps
outputs: "flag lifecycle + targeting rules + inventory."
sideEffects: []
dependencies: []
stopCondition: "Lifecycle documented; targeting rules defined; flag inventory saved."
risk: "medium"
trustTier: "3"
maxIterations: "4"
promptVersion: "2.0"
artifactType: "feature-flag"
modelTier: "reasoning"
evaluators: ["behavioral", "regression"]
fixturesPath: .agents/skills/platform/fixtures/behavioral/devops-feature-flags.json
diataxis: "how-to"
tags: ["devops"]
compatibility: []
approvalRequired: "true"
approvalFor: []
---

## Contract

- Input: features to control, rollout requirements, environments.
- Output: flag lifecycle + targeting rules + inventory.
- Scope: designs flag system; does not deploy flags unless explicitly instructed.
- Rule: designs flag system; does not deploy flags unless explicitly instructed.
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

Emit `DevopsFeatureFlagsArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/devops-feature-flags/{identifier}.json`
- Markdown view: same filename with `.md` extension


# Feature Flag System Design

Design a **feature flag system** — rollouts, targeting, kill switches — with lifecycle management and operational runbooks.

## P1 Controls

- Emit a flag change manifest with owner, targeting identity, expiry, rollout percentage, dependencies, kill switch, rollback, capacity/error-budget guardrails, and audit evidence.
- Default deny when flag policy, identity, provenance, or control-plane state is unavailable; preserve immutable evaluation and mutation evidence.
- Include fixtures for stale clients, conflicting rules, targeting leakage, control-plane outage, rollback failure, and budget breach.

## Process

### 1. Flag types
- **Release flag:** hide unfinished features from users; enable in dev/staging.
- **Experiment flag:** A/B test; percentage split; metric tracking.
- **Ops flag:** kill switch / circuit breaker (e.g. disable expensive recommendation engine).
- **Permission flag:** gradual rollout to user segments (beta users, tiers, regions).

**Completion criterion:** flag types mapped to features.

### 2. Lifecycle design
Every flag goes through:
1. **Created:** default off.
2. **Gradual rollout:** 1% → 10% → 50% → 100%.
3. **Full release:** flag kept for quick rollback or removed if not needed.
4. **Retired:** removed from code within N sprints.

**Completion criterion:** lifecycle documented per flag type.

### 3. Targeting rules
- Percentage-based (random or deterministic).
- User segment (tier, region, language, plan type).
- Environment (dev / staging / prod).
- Custom rules (date-based, device type, account age).

**Completion criterion:** targeting rules template saved.

### 4. Kill switches and emergency rollback
- Ops flags: what to do if the flag causes an outage? (disable immediately; have runbook)
- Rollback time: must be < 5 minutes for critical paths.
- Alert: flag change should trigger an alert to on-call.

**Completion criterion:** kill switch runbook saved.

### 5. Flag inventory
Per flag: name, owner, purpose, type, created date, retirement date, dependencies.

**Completion criterion:** inventory saved and reviewed quarterly.

### 6. Deliver
Flag lifecycle document + targeting rules template + flag inventory.

## Completion

- the skill's completion criteria are explicitly checked
- the artifact is saved and validated
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off
---
@include .agents/skills/platform/contract-base.xml

## P0/P1 Governance Controls

- Every flag has an owner, purpose, risk tier, creation date, expiry/retirement date, kill-switch procedure, and approval boundary per environment.
- Production changes require protected-environment approval and an auditable change record; emergency disablement is authorized separately and reviewed afterward.
- Targeting rules are deterministic, deny-by-default for new cohorts, and tested against unintended exposure. Record evaluation evidence without exposing user secrets.
- Flag rollout is tied to canary metrics and rollback criteria. Verify disablement and recovery, not only the control-plane API response.
- Detect expired, orphaned, conflicting, or permanently enabled flags in CI and scheduled drift checks; block high-risk expiry violations and assign an owner for every exception.
- Treat flag-service timeouts and flaky reads as unknown and fail safe to the documented default. Bounded retries do not establish successful verification.
## Invocation

- Use when: The request materially matches this devops skill's declared capability and requires its procedure or artifact.
- Do not use when: The request is only adjacent, asks for a different artifact, or lacks the context required by this skill.
- First action: State the matched objective, inspect declared inputs, and report missing context before acting.
- Delegation: Delegate only bounded independent work with an explicit output, scope, and verification contract.
- Evidence: return the declared artifact, validation result, blockers, and next consumer; never claim execution that did not occur.

## Evidence

- Confirm that the devops-feature-flags result satisfies its declared output contract and record the checks, assumptions, blockers, and residual risks that support completion.
- Preserve evidence for the devops-feature-flags workflow so a later agent can verify the result without relying on an unstated inference.
 