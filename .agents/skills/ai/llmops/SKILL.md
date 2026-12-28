---
name: "llmops"
category: "ai"
maturity: "stable"
version: "1"
description: "LLMOps (deployment, monitoring, A/B testing, prompt management, cost optimization, evaluation pipelines)"
license: "MIT"
capabilities:
  - apply llmops methods within explicit ai boundaries
  - analyze llmops (deployment, monitoring, a/b testing, prompt management, cost optimization, evaluation pipelines) with assumptions, constraints, and failure modes
  - produce and validate a ai artifact with evidence, decisions, and next steps
outputs: "deployment manifest + monitoring config + A/B spec + prompt registry + evaluation pipeline."
sideEffects: []
dependencies: []
stopCondition: "Deployment published; monitoring active; evaluation pipeline green."
risk: "medium"
trustTier: "3"
maxIterations: "8"
promptVersion: "2.0"
artifactType: "ai"
modelTier: "reasoning"
evaluators: ["behavioral", "regression"]
fixturesPath: .agents/skills/platform/fixtures/behavioral/llmops.json
diataxis: "how-to"
tags: ["ai"]
compatibility: []
approvalRequired: "true"
approvalFor: []
---

## Contract

- Input: LLM application, deployment target, acceptance criteria.
- Output: deployment manifest + monitoring config + A/B spec + prompt registry + evaluation pipeline.
- Scope: deploys and configures LLM operations; does not build model weights.
- Rule: deploys and configures LLM operations; does not build model weights.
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

Emit `LlmopsArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/llmops/{identifier}.json`
- Markdown view: same filename with `.md` extension


# LLMOps

Deploy, monitor, and operate LLM applications in production with discipline.

## Process

### 1. Pre-flight acceptance
Collect: traffic targets, latency budget, error budget, token cost budget, failure mode table.

**Completion criterion:** acceptance document with targets and failure modes.

### 2. Deployment manifest
Package container: pinned base image, dependencies, secrets, LLM endpoint, prompt registry ref.
Publish to registry; configure staging and production manifests; define rollback and health checks.

**Completion criterion:** manifest versioned; staged deploy green.

### 3. Monitoring and alerting
Emit metrics: latency (p50/p95/p99), error rate (4xx/5xx), token usage (input/output), cost per request, token budget burn rate.
Alert thresholds: latency exceed, error budget burn, cost anomaly, token bucket exhaustion.

**Completion criterion:** dashboards and alerts live with runbook links.

### 4. Prompt and chain management
Version prompts and chains; validate against acceptance suite; promote only after green evaluation.
Tag with model, intent, and environment; support rollback to prior tagged version.

**Completion criterion:** prompt registry at expected version; rollback tested.

### 5. Cost optimization
Token budgets per workload; model routing by complexity; prompt compression; response caching with TTL.
Fallback to cheaper model on budget breach; token bucket refill policy.

**Completion criterion:** cost per request under budget with error budget intact.

### 6. A/B experiment
Hypothesis: prompt variant or model swap improves acceptance metric.
Traffic split: staged ramp; success criteria; duration; sample size.
Guardrail: latency, cost, error rate must stay within budgets.

**Completion criterion:** experiment spec accepted; lift measured; winner promoted or rolled back.

### 7. Evaluation pipeline
Canary deploy: run evaluation dataset against new deploy; regression gate: no metric drops beyond threshold.
Promote or rollback based on canary result; report saved to run log.

**Completion criterion:** canary green; production promoted or rolled back.

## Rules

- No deploy without manifest and health check.
- No A/B lift accepted without guardrail metrics green.
- No cost optimization accepted without error budget intact.
- No prompt promoted without evaluation green.

## Reproducibility and Safety Contract

- Every deployment, prompt, model, tool schema, dataset/eval set, and configuration has an immutable version/digest manifest with owner, ACL, provenance, rollback target, and environment.
- Treat deployment, monitoring, and evaluation as stateful: use `planned`, `observed`, `blocked`, and `rolled_back`; do not claim publication, green health, or active monitoring without recorded evidence.
- Enforce per-request and aggregate cost, latency, token, concurrency, and bounded-retry budgets. Stop or fail closed on repeated errors, unsafe output, prompt/tool injection, PII exposure, missing citations, or budget breach.
- Maintain negative/adversarial fixtures, contamination-checked holdouts, calibration/confidence signals, citation provenance, and schema-compatibility tests before promotion.

## Completion

- the skill's completion criteria are explicitly checked
- the artifact is saved and validated
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off
---
@include .agents/skills/platform/contract-base.xml
## Invocation

- Use when: The task involves model design, evaluation, prompting, RAG, MLOps, or AI system behavior.
- Do not use when: The request is ordinary application work with no model-specific decision.
- First action: Define task, data, model boundary, evaluation rubric, failure modes, and cost budget.
- Delegation: Use specialized evaluators or independent baselines; one model judgment is not proof.
- Evidence: return the declared artifact, validation result, blockers, and next consumer; never claim execution that did not occur.

## Evidence

- Confirm that the llmops result satisfies its declared output contract and record the checks, assumptions, blockers, and residual risks that support completion.
- Preserve evidence for the llmops workflow so a later agent can verify the result without relying on an unstated inference.
 