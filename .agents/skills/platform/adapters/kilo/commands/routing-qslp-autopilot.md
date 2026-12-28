---
description: "When invoked as QSLP or an all-Skills update request, immediately execute the governed modify-all campaign: inventory, research, plan, delegate, implement, verify, review, and release each repository Skill individually. Do not return a plan-only explanation."
---
# qslp-autopilot

When to use: When invoked as QSLP or an all-Skills update request, immediately execute the governed modify-all campaign: inventory, research, plan, delegate, implement, verify, review, and release each repository Skill individually. Do not return a plan-only explanation.

## Workflow

1. **Establish the fixed point.** Read `docs/reference/agents/index.md`, repository policies, the QSLP schemas, and prior campaign artifacts. Record repository/revision, working-tree digest, canonical Skill paths and digests, generated-view...
2. **Inventory and assess every Skill.** Run `scripts/skill-inventory.mjs` and treat its sorted `entries` and `scopeDigest` as the QSLP inventory authority. Enumerate canonical `.agents/skills/**/SKILL.md` files, not aliases or generated ca...
3. **Research current practice.** For each material question, create a schema-valid `research-dossier` using `schemas/qslp/research-dossier.schema.json`. Invoke `research`, relevant research Skills (including `github-project-analysis` when...
4. **Decide and plan individually.** Apply the selected profile contract in Profiles and Scope, then assign each Skill exactly one disposition: `adopt`, `improve`, `defer`, `reject`, `investigate`, `no-change`, or `blocked`. For `adopt`/`im...
5. **Create work items and branches.** Run `work-item-router` and the required engineering preflight. Create/reconcile the campaign parent Issue with `issue-operations`; use `to-spec` for the bounded campaign spec and `to-tickets` for indep...
6. **Build and deploy the agent graph.** Use `skill-graph-engineering` to produce an acyclic, goal-complete DAG and `agent-orchestration` to define coordinator, researcher/analyst, implementer, and independent verifier roles. Dispatch typed...
7. **Implement and validate one Skill at a time.** Give the implementer only the approved plan and exact Skill path scope. Use `skill-testing-framework` for structural and adversarial checks, `evaluate-skill` for routing/behavior regression...
8. **Publish, review, and ship.** After local gates pass, use `publish-open-pr` for the explicitly approved push and PR; use `pr-operations` to reconcile provider state. Run independent `review-pr`; repair findings with `review-fix-loop`/`i...

## Deliverables

- QslpCampaignArtifact validated against schemas/qslp/qslp-campaign.schema.json, linked to per-skill plans, implementations, verifications, and release evidence

## Guardrails

- risk: high; trust tier: 4; approval required: yes
- side effects: delegated-local-repository-effects-only, delegated-remote-effects-only-with-explicit-effect-approval
- isolation: none; model tier: router

Stop when: Return state COMPLETED and status COMPLETE only after every in-scope Skill has an evidence-backed disposition, every selected update is independently verified, all required PR gates pass, and either the approved release is reconciled or a no-release decision is evidence-backed because no candidate exists. Otherwise checkpoint as BLOCKED, STALE, VALIDATION_FAILED, or OUTCOME_UNKNOWN with an exact next action.
