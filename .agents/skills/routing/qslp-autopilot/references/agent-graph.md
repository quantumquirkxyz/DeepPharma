# Agent Graph

Load this reference for Process step 6. The graph coordinates real Skill invocations and agent work; a graph document alone does not prove that a worker ran.

## Graph Construction

Use `skill-graph-engineering` with the canonical inventory, declared dependencies/capabilities, and campaign acceptance criteria. Use typed dependency edges for prerequisites and workflow/order edges for the campaign sequence. Keep the graph acyclic, goal-complete, reachable, and executable before dispatch. Do not infer a dependency merely because two skills have similar names.

Represent each per-Skill operation as a bounded subgraph with at least these phases:

`assess -> research/contrast -> decide/plan -> approve -> implement -> verify -> publish/review -> ship`

The approval, implementation, and verification edges are mandatory. The campaign DAG may schedule research/critique roles in parallel only for the currently active Skill operation. It must serialize Skill implementation and child-PR shipping. A dependency change invalidates the affected subgraph and requires a new graph verification.

Each node records:

```text
nodeId, campaignId, operationId, skillId, phase, roleId
inputArtifactRefs, inputDigests, outputSchema, outputRef
dependencies, requiredCapabilities, tools, readOnly
authorityPolicy, approvalGate, budget, retryPolicy
checkpointPolicy, verifier, stopCondition, status, limitations
```

Use `agent-orchestration` to define the run-level authority matrix, state transitions, observability, and escalation. Use `subagent-swarm` to dispatch workers and collect typed results. The coordinator is the sole integration owner.

## Roles And Boundaries

| Role | Responsibility | Permission boundary | Required output |
|---|---|---|---|
| Coordinator | Inventory, graph, issue sequence, budgets, handoffs, integration, campaign state | May schedule and verify; cannot self-approve an effect | Campaign plan, graph, progress/checkpoint, final artifact |
| Researcher | Current web and repository research for one Skill | Read-only; no edits, issues, commits, or publication | Claim ledger with sources, dates, conflicts, limitations |
| Skill analyst | Review the current Skill and its consumers/tests | Read-only; cannot approve its own recommendation | Review matrix and disposition proposal |
| Implementer | Apply one approved Skill plan | Write only listed canonical paths/tests; no push, PR, merge, or release | Candidate changes, tests, digests, commit request |
| Independent verifier | Re-run acceptance, negative, and relevant regression checks | Read-only; no repair or publication; does not rely on worker narrative | Pass/fail/blocked verdict with criterion-level evidence |
| Publisher/shipper | Invoke the repository's owning publication/shipping Skill | Exact approved branch/PR/merge effect only | Provider receipt and reconciled target identity |

Do not let an implementer verify itself or let a verifier repair the change it rejects. A coordinator may review and synthesize, but critical verification must use a separate agent/context and independently inspect the artifact and test results.

## Delegation Brief

Validate every worker request against `.agents/skills/platform/schemas/delegation-brief.schema.json` (`#/$defs/DelegationBrief`). Supply all required fields, not merely a natural-language prompt:

- Identity: `briefId`, `schemaVersion`, `traceId`, `runId`, `parentId`, `roleId`, `checkpointId`, `leaseExpiry`.
- Task: one `objective`, `inputDigest`, `sourceDigests`, `outputSchema`, `outputFormat`, and observable `stopCondition`.
- Authority: `authorityPolicy.scope`, exact `capabilities`, `readOnly`, `boundaries`, and listed `sources`/`toolGuidance`.
- Safety: `quota`, `effortBudget`, `retentionPolicy`, `redactionPolicy`, `contextIsolation`, and `signature` from the supported handoff mechanism.
- Optional `expectedArtifactPath` only when a worker is authorized to write that exact output.

Workers return a bounded summary plus artifact/evidence references, digests, status, limitations, and next owner. Never accept a transcript as a typed handoff. Do not fabricate a signature, approval, verifier reference, or execution result; if the host cannot produce a required field or verify the handoff, block that node.

## Dispatch, Conflicts, And Recovery

1. Freeze the same fixed point for all concurrent research/critique briefs for the active Skill.
2. Give each worker least-privilege tools, context, sources, and a finite quota; use isolated context for independent verification.
3. Collect outputs by brief/trace ID and verify schema, source digests, scope, role boundary, and stop condition.
4. Preserve disagreements as separate claims with their evidence. Resolve only against source evidence and acceptance criteria; otherwise set `investigate`/`blocked`.
5. Accept implementation only after the independent verifier passes every required criterion. Then the coordinator moves to the owning publication/review Skill.
6. On worker timeout, malformed output, expired lease, or budget exhaustion, quarantine its result and checkpoint. Retry only a classified transient failure with a changed or reconciled attempt; never replay an unknown mutation.

If subagent dispatch or independent verification is unavailable, continue only safe read-only preflight work. Do not implement or declare the campaign complete until the required graph-backed swarm can be deployed and verified.
