---
name: "cost-optimization"
category: "devops"
maturity: "stable"
version: "1"
description: "Design FinOps strategies — rightsizing, spot instances, committed use, budgets, showback/chargeback — with cost visibility and optimisation guardrails."
license: "MIT"
capabilities:
  - apply cost optimization methods within explicit devops boundaries
  - analyze design finops strategies — rightsizing, spot instances, committed use, budgets, showback/chargeback — with cost visibility and optimisation guardrails with assumptions, constraints, and failure modes
  - produce and validate a devops artifact with evidence, decisions, and next steps
outputs: "FinOps architecture + cost visibility design + rightsizing recommendations + budget and showback plan."
sideEffects: []
dependencies: []
stopCondition: "Architecture diagram saved; visibility design documented; rightsizing recommendations complete; budget and showback plan filled."
risk: "medium"
trustTier: "3"
maxIterations: "7"
promptVersion: "2.0"
artifactType: "devops"
modelTier: "reasoning"
evaluators: ["behavioral", "regression"]
fixturesPath: .agents/skills/platform/fixtures/behavioral/cost-optimization.json
diataxis: "how-to"
tags: ["devops"]
compatibility: []
approvalRequired: "true"
approvalFor: []
---

## Contract

- Input: current cloud spend, workload inventory, performance requirements, budget constraints, team structure.
- Output: FinOps architecture + cost visibility design + rightsizing recommendations + budget and showback plan.
- Scope: designs FinOps strategy; does not execute infrastructure changes or purchases unless explicitly instructed.
- Rule: designs FinOps strategy; does not execute infrastructure changes or purchases unless explicitly instructed.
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

Emit `CostOptimizationArtifact` as both:
- JSON: `.agents/skills/platform/artifacts/cost-optimization/{identifier}.json`
- Markdown view: same filename with `.md` extension


# Cost Optimization (FinOps)

Design a **FinOps** strategy for cloud cost visibility, rightsizing, spot instances, committed use, budgets, and showback/chargeback.

## Process

### 1. Frame the cost optimisation problem
- Current spend baseline: total cloud spend, top cost drivers, spend by service, team, environment.
- Waste categories: idle resources, over-provisioned instances, unoptimised storage, data transfer costs, unused licenses.
- Performance requirements: minimum CPU, memory, IOPS, network throughput; SLA constraints.
- Team accountability: who owns which resources; showback vs chargeback model.

**Completion criterion:** spend baseline documented; waste categories identified; team accountability model defined.

### 2. Cost visibility and reporting
- Cost allocation: tags, labels, projects, folders; enforce tagging policy.
- Reporting cadence: daily, weekly, monthly; anomaly detection thresholds.
- Dashboards: spend by service, team, environment; forecast vs actual; unit economics (cost per request, cost per user).
- Alerting: budget threshold alerts, anomalous spend spikes, forecast exceedance.

**Completion criterion:** cost visibility design documented with allocation tags, reporting cadence, and alert thresholds.

### 3. Rightsizing and instance strategy
- Rightsizing analysis: CPU and memory utilisation metrics; instance type recommendations; storage tier selection.
- Spot and preemptible instances: suitable workloads (batch, stateless, fault-tolerant); checkpoint and retry strategy; fallback to on-demand.
- Autoscaling: vertical (instance type change) and horizontal (replica count); target tracking vs step scaling.
- Storage optimisation: lifecycle policies, tier selection (standard, infrequent, archive), snapshot retention.

**Completion criterion:** rightsizing recommendations documented with utilisation thresholds and instance strategy.

### 4. Committed use and reserved capacity
- Committed use discounts (CUD): 1-year or 3-year commitment; scope (resource, service, region); exchangeability.
- Savings plans: flexible across instance families, OS, tenancy; compute-only vs specific scopes.
- Reservation management: existing reservation coverage, expiry tracking, renewal process, reservation exchange.
- RI / CUD coverage targets: baseline load commitment; variable load on spot or on-demand.

**Completion criterion:** committed use strategy documented with coverage targets and renewal calendar.

### 5. Budgets, showback, and chargeback
- Budgets: per team, per environment, per project; alert thresholds (50%, 80%, 100%, 120%).
- Showback: cost visibility to teams without direct charge; transparency and accountability.
- Chargeback: direct cost allocation to teams or projects; reconciliation process; dispute handling.
- Guardrails: spend caps, approval workflow for large purchases, anomaly-based blocking.

**Completion criterion:** budget, alert, and showback/chargeback plan saved.

## P1 Controls

- Emit a cost-change manifest for each recommendation: baseline window, source billing export digest, allocation policy version, owner, expected savings, capacity/performance guardrails, approval, rollback, and expiry.
- Express tagging, budget, procurement, and spend-cap rules as policy-as-code; missing identity, pricing, allocation, or policy evidence fails closed and blocks automated action.
- Preserve immutable cost and capacity evidence with query/config digests, currency and rate-card versions, timestamp, and provenance; distinguish observed spend from modeled savings.
- Define a kill switch for automated rightsizing, spot migration, and commitment purchases. Abort on SLA/error-budget breach, insufficient headroom, anomalous pricing, or uncertain attribution.
- Include fixtures for burst demand, regional price drift, missing tags, shared resources, spot interruption, quota exhaustion, forecast error, and a negative-savings outcome.
- Track capacity and error budgets alongside financial budgets so cost reductions cannot silently consume availability or latency objectives.

## Rules

- Rule: enforce tagging and cost allocation policies before implementing visibility or chargeback.
- Rule: rightsizing recommendations must be validated against performance requirements and SLAs before execution.
- Rule: use spot instances only for fault-tolerant workloads with checkpoint and retry; never for stateful or latency-critical workloads without fallback.
- Rule: committed use discounts should cover baseline load; variable load should stay on spot or on-demand.
- Rule: alert on budget thresholds before overspend; implement approval workflow for large or anomalous purchases.

## Completion

- the skill's completion criteria are explicitly checked
- the artifact is saved and validated
- any blockers or skipped validations are documented
- the next consumer is identified or the work is handed off
---
@include .agents/skills/platform/contract-base.xml
## Invocation

- Use when: The request materially matches this devops skill's declared capability and requires its procedure or artifact.
- Do not use when: The request is only adjacent, asks for a different artifact, or lacks the context required by this skill.
- First action: State the matched objective, inspect declared inputs, and report missing context before acting.
- Delegation: Delegate only bounded independent work with an explicit output, scope, and verification contract.
- Evidence: return the declared artifact, validation result, blockers, and next consumer; never claim execution that did not occur.

## Evidence

- Confirm that the cost-optimization result satisfies its declared output contract and record the checks, assumptions, blockers, and residual risks that support completion.
- Preserve evidence for the cost-optimization workflow so a later agent can verify the result without relying on an unstated inference.
 