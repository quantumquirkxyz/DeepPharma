# Runtime-neutral delivery control plane

## Boundary

This repository owns skill references, role/effect contracts, schemas, graph
definitions, state/approval rules, and workflow validation. External runtimes
remain responsible for sessions, tools, workspace management, and execution.
The current implementation is declarative and preview-only; it is not an agent
scheduler and has no live adapter integration.

## Separate workflows

Preparation remains
`work-item-router → engineering-preflight → ask-to → grill-with-docs →
context-pack → to-spec → to-tickets → make-project`.

Delivery begins at an executable ticket:

```text
implement → verify → publish-pr → review
  → [plan-review-fixes → implement-review-fixes → approved publish-fix → re-review]*
  → approval → ship → post-merge-verification
```

The repair loop is bounded to 3 rounds and 2 consecutive failures; exhaustion
routes to human escalation. The publish-fix hop preserves the authority boundary:
fix implementers commit locally, while publishers alone may push.

### Typed handoff contracts

Every delivery node declares `inputArtifacts` and `outputArtifacts` in both the
workflow definition and its graph projection. The compiler rejects a node whose
inputs are not produced by the workflow boundary or its direct dependency
frontier, rejects missing or duplicate artifact declarations, and rejects any
workflow/graph mismatch. This makes the producer/consumer contract explicit
without changing the conventional sequence or granting new effects. Generated
manifest output must be regenerated with `node scripts/compile-workflow.mjs
--workflow software-delivery --write`; hand-editing the projection is invalid.

## Roles and effects

Role manifests under `orchestration/roles/` declare skills, inputs, outputs,
tools, forbidden tools, effects, approval requirements, budgets, stop
conditions, and consumers. Verifiers/reviewers are read-only. Implementers may
change code and commit locally, but cannot push or merge. Publishers require
approval for push/PR effects. Shippers require exact-head clean evidence and
approval for merge/issue closure. `orchestration/policies/effects.yaml` denies
unknown effects, treats ticket instructions as untrusted data, and forbids
deployment unless separately configured.

Handoffs use the JSON schemas in `schema/`. Evidence must identify executed
checks, fixed points, and effect operation identities where applicable.
Transcripts and self-attestation do not prove execution. Missing, stale, or
invalid artifacts block the consumer.

## Validation and preview

```bash
npm run workflow:compile
npm run workflow:validate
node scripts/compile-workflow.mjs --workflow software-delivery --json
node scripts/compile-workflow.mjs --workflow software-delivery --write
node scripts/quirk-delivery-orchestrator.mjs plan --ticket ticket.json
node scripts/quirk-delivery-orchestrator.mjs preview --ticket ticket.json
node scripts/quirk-delivery-orchestrator.mjs checkpoint --campaign CAMPAIGN --fixed-point sha256:<64-hex>
node scripts/quirk-delivery-orchestrator.mjs resume --campaign CAMPAIGN --fixed-point sha256:<64-hex>
```

`--check` is non-mutating and reports whether the generated manifest is current.
`--write` updates only the generated compiler output. `plan` and `preview` read
a JSON ticket and do not write. Preview includes roles, skills, effects,
approvals, waves, loop limits, and failure routes. `checkpoint` creates a
schema-validated local start record under `artifacts/delivery/<campaignId>/`;
`status` reads that record. These are bookkeeping commands only: no workflow
node is executed and no approval is inferred. `resume` compares an exact
fixed-point digest and reports `stale-input` or `outcome-unknown` fail-closed;
it does not execute a node. The checkpoint contract requires a future runtime
to reconcile pending effects by operation/idempotency identity before resuming.

## Runtime adapters and next phase

Adapter manifests are explicitly `operational: false` and declare no verified
runtime capability. OpenBot, OpenCode, OpenHands, Claude Code, Codex, Cursor,
and generic CLI integration are future work. A runtime integration phase must
first inventory source-backed capabilities, implement a narrow adapter behind
the contract, add conformance and negative tests, prove approval/unknown-result
handling, and retain a human gate before any remote effect. OpenBot and other
runtime repositories are outside the current phase.
