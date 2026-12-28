---
name: gate-post-merge
category: platform
maturity: stable
version: 1
description: Post-deployment quality gate triggered on merge-to-main events. Runs canary smoke test, production health check, and feature flag verification. Alerts on failure without blocking the workflow.
license: MIT
capabilities:
  - run canary and health checks
  - produce quality gate artifact
  - validate quality gate completion criteria
  - trace gate post merge decisions across inputs, constraints, and failure paths
  - validate platform outcomes with evidence, assumptions, and explicit next steps
outputs:
  - type: object
    name: GatePostMergeArtifact
    properties:
      trigger: { type: string, enum: [merge-to-main] }
      checks:
        type: array
        items:
          type: object
          properties:
            name: { type: string }
            status: { type: string, enum: [passed, failed, skipped, timed_out, partial, inconclusive, quarantined] }
            durationMs: { type: integer }
            output: { type: string }
      blockOnFailure: { type: boolean }
      alertOnFailure: { type: boolean }
      result: { type: string, enum: [completed, blocked, failed, partial] }
    required: [trigger, checks, blockOnFailure, alertOnFailure, result]
sideEffects: []
dependencies: []
stopCondition: Post-deployment quality gate triggered on merge-to-main events complete; structured result returned; completion criteria checked.
risk: medium
trustTier: 3
maxIterations: 3
modelTier: fast
promptVersion: "2.0"
artifactType: plan
evaluators:
  - behavioral
  - regression
fixturesPath: .agents/skills/platform/fixtures/behavioral/gate-post-merge.json
diataxis: how-to
tags: [quality, production, canary, gate]
compatibility: [deployment, observability, ship-subissue]
approvalRequired: false
approvalFor: []
---

## Invocation

- Use when: the request requires this platform capability or its declared operational procedure.
- Do not use when: the request belongs to a domain skill, asks for unrelated advice, or lacks the required operational context.
- First action: identify the target environment, inspect prerequisites, and state the safe execution boundary before changing state.
- Delegation: delegate only bounded diagnostics or verification with explicit scope, evidence, and rollback expectations.
- Evidence: return the changed artifact or diagnostic result, validation status, blockers, and next consumer; never claim execution that did not occur.

## Contract

- Input: merge-to-main event, deployment metadata, production environment config.
- Output: `GatePostMergeArtifact` with canary, health, and feature flag results.
- Scope: post-deployment checks only — canary smoke, health check, feature flag verification.
- Rule: do not block the workflow on failure — alert instead.
- Rule: canary must reach minimum traffic threshold before health check runs.
- Rule: feature flag verification checks that new flags are present and correctly targeted.
- Rule: canary promotion requires statistical evidence; timeout, partial, flaky, or inconclusive evidence never promotes.

## Provenance

| Question | Answer |
|---|---|
| What is the source of truth? | The merge-to-main event and deployment metadata |
| What is in scope? | Canary smoke test, production health check, feature flag verification |
| What is explicitly out of scope? | Full regression suite, load tests, manual QA |
| Who or what consumes this artifact afterward? | `observability` or incident-response if failures detected |
| What evidence proves it is done? | All checks completed, alerts sent if failures, structured result returned |
| What risk remains? | Canary may not catch all issues; health checks are surface-level; feature flags may have incomplete rollout |

## Artifact

Return `GatePostMergeArtifact` as structured output in the current response. Do not write local artifact files unless the user explicitly asks for an export.

## Process

### 1. Verify release provenance
Verify deployed digest against the attested build, SBOM, provenance, and approved commit. Record verifier identity and authorization. Mismatch or missing evidence stops promotion and starts rollback evaluation.

### 2. Trigger canary smoke test
Deploy to canary environment (5-10% traffic). Run smoke tests against canary endpoints. Wait for success or timeout.

### 3. Run production health check
Query production health endpoints. Check: response time, error rate, database connectivity, cache hit rate. Compare against SLO thresholds.

### 4. Verify feature flags
Check that all feature flags introduced in this merge are present in the flag service, have correct targeting rules, and default to off for safety.

### 5. Verify rollback readiness and authorization
Confirm an authorized rollback decision-maker, target last-known-good digest, data-compatibility assessment, and a reversible runbook. Execute or rehearse the approved rollback path where policy requires it, and record completion plus recovery evidence. A bypass requires explicit approver, reason, scope, expiry, and post-incident audit.

### 6. Alert on failure
If any check fails:
- Send alert to incident channel (Slack, PagerDuty, etc.)
- Tag the merge commit with failure metadata
- Do NOT block the workflow — merge already happened

### 7. Aggregate results
Compile all check results into `GatePostMergeArtifact`. Terminal state:
- All `passed` → `completed`
- Any `failed` → `failed` (but workflow not blocked)
- Any `timed_out`, `partial`, or `inconclusive` → `partial`; alert and do not promote

## Completion

- canary smoke test completed
- production health check completed
- feature flag verification completed
- alerts sent if any check failed
- structured result returned
- canary evidence includes sample size, exposure duration, comparison baseline, confidence/uncertainty, and decision threshold
- deployed digest, SBOM, provenance, attestation, rollback authorization, and verification evidence are recorded
- bypass and quarantine records include owner/approver, reason, expiry, issue, and audit outcome


## P0/P1 Release Verification

- Verify the deployed image/artifact digest against the attested build, SBOM, and provenance before traffic is shifted; unsigned or mismatched artifacts alert and trigger rollback evaluation.
- Treat the canary as a measured promotion gate: verify minimum traffic, duration, error rate, latency, saturation, key business signals, and rollback readiness before each increase.
- Verify rollback by executing the approved rollback path in the protected environment or an equivalent controlled rehearsal; record target digest, completion, health recovery, and data-compatibility result.
- Protected-environment approvals remain explicit and auditable. This gate may alert and recommend rollback, but cannot bypass an approval boundary or silently mutate production.
- Timeouts and flaky health probes are inconclusive, not successful. Retry within a bounded window, then alert with evidence and preserve the last known-good revision.
- Verify feature-flag targeting, expiry/owner metadata, and kill-switch availability as part of post-merge checks.
- Quarantine flaky probes only with owner, expiry, linked issue, and re-entry condition; quarantine cannot support promotion.
- Preserve partial observations and stop on missing statistical power, unverifiable provenance, unavailable rollback authorization, or failed isolation.
