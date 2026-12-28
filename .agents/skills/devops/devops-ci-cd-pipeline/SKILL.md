---
name: "devops-ci-cd-pipeline"
category: "devops"
maturity: "stable"
version: "1"
description: "Design CI/CD pipelines — build, test, security scan, deploy, rollback — with reproducible steps, environment parity, and deployment gates."
license: "MIT"
capabilities:
  - apply devops ci cd pipeline methods within explicit devops boundaries
  - analyze design ci/cd pipelines — build, test, security scan, deploy, rollback — with reproducible steps, environment parity, and deployment gates with assumptions, constraints, and failure modes
  - produce and validate a devops artifact with evidence, decisions, and next steps
outputs: "pipeline definition + gate rules + rollback plan."
sideEffects: []
dependencies: []
stopCondition: "Pipeline file saved; gate rules documented; rollback plan present."
risk: "medium"
trustTier: "3"
maxIterations: "5"
promptVersion: "2.0"
artifactType: "devops"
modelTier: "reasoning"
evaluators: ["behavioral", "regression"]
fixturesPath: .agents/skills/platform/fixtures/behavioral/devops-ci-cd-pipeline.json
diataxis: "how-to"
tags: ["devops"]
compatibility: []
approvalRequired: "true"
approvalFor: []
---

## Contract

- Input: application architecture, deployment environment, quality requirements.
- Output: pipeline definition + gate rules + rollback plan.
- Scope: defines pipeline; does not execute production deployment unless explicitly instructed.
- Rule: defines pipeline; does not execute production deployment unless explicitly instructed.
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

Emit `DevopsCiCdPipelineArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/devops-ci-cd-pipeline/{identifier}.json`
- Markdown view: same filename with `.md` extension


# CI/CD Pipeline Design

Design a **CI/CD pipeline** — build, test, security, deploy, rollback — with reproducible steps and deployment gates.

## Process

### 1. Define stages
- **Build:** compile / package / dependency install; reproducible (lock files, container).
- **Test:** unit, integration, contract, performance; must pass before deploy.
- **Security:** dependency scan, secret scan, static analysis (SAST), dynamic (DAST if applicable).
- **Deploy:** to staging first; promotion to prod with gate.
- **Rollback:** automated (revert to previous version) or manual (with decision log).

**Completion criterion:** stages named; order defined; gates stated.

### 2. Environment parity
- Dev / staging / production use identical container images / dependency versions.
- Configuration is externalised (env vars / configmaps / secrets manager), not baked into image.
- Database migrations run before deploy; rollback plan for migration errors.

**Completion criterion:** parity checklist saved.

### 3. Deployment gates
- All tests pass.
- Security scan clean (no critical / high vulnerability unmitigated).
- Approval required for production (manual or automated based on risk).
- Feature flags for gradual rollout.

**Completion criterion:** gate rules saved.

### 4. Rollback
- Previous version kept (blue/green or rolling with old pods)
- Rollback trigger: error rate threshold, latency spike, manual decision.
- Rollback time target (e.g. < 5 minutes for stateless; < 15 minutes for stateful).

**Completion criterion:** rollback plan saved.

### 5. Deliver
Pipeline file (YAML / JSON / script), gate rules, rollback plan, environment parity checklist.

## P1 Controls

- Emit a release manifest with artifact digests, provenance, environment, approvals, rollout/rollback, kill switch, capacity/error budgets, and verification status.
- Apply policy-as-code with fail-closed behavior for untrusted artifacts, missing attestations, unavailable gates, or ambiguous deployment outcomes.
- Preserve immutable pipeline evidence and fixtures for duplicate delivery, partial rollout, failed rollback, secret absence, and timeout; label unexecuted checks.

## Rules

- Rule: make build, test, security, deploy, and rollback stages explicit.
- Rule: use reproducible dependencies, pinned tool versions, and consistent runtime images.
- Rule: block promotion on failing tests, critical security findings, or missing artifacts.
- Rule: deploy to lower environments before production and define approval gates.
- Rule: include rollback triggers, rollback target, and expected recovery time.

## Completion

- the skill's completion criteria are explicitly checked
- the artifact is saved and validated
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off
---
@include .agents/skills/platform/contract-base.xml

## 2026 Security Controls (P0/P1)

- Apply least agency to runners, tokens, deploy tools, and environments; isolate build, test, signing, and release authorities to prevent confused deputy and tool injection.
- Require SBOM, VEX handling, signed provenance, SLSA target, Sigstore verification, secret/PII redaction, immutable artifact digests, and audit evidence at promotion gates.
- Inputs declare source, builder, trust roots, environments, approvals, data classification, and rollback target. Outputs include gate evidence, refused actions, mutation log, rollback rehearsal, and residual unknowns.
- Require explicit approval for production, privilege, signing, secret access, migrations, and policy exceptions. Add refusal/non-action and adversarial mutation fixtures.
- Stop on failed verification, injection, secret exposure, missing approval, drifted provenance, or untested rollback; do not describe recommendations as legal compliance.
## Invocation

- Use when: The request materially matches this devops skill's declared capability and requires its procedure or artifact.
- Do not use when: The request is only adjacent, asks for a different artifact, or lacks the context required by this skill.
- First action: State the matched objective, inspect declared inputs, and report missing context before acting.
- Delegation: Delegate only bounded independent work with an explicit output, scope, and verification contract.
- Evidence: return the declared artifact, validation result, blockers, and next consumer; never claim execution that did not occur.

## Evidence

- Confirm that the devops-ci-cd-pipeline result satisfies its declared output contract and record the checks, assumptions, blockers, and residual risks that support completion.
- Preserve evidence for the devops-ci-cd-pipeline workflow so a later agent can verify the result without relying on an unstated inference.
 