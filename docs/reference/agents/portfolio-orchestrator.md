# Repository portfolio orchestration

## Boundary

The one-ticket delivery workflow in
[`delivery-control-plane.md`](delivery-control-plane.md) describes implement,
verify, publish, review, repair, approval, ship, and post-merge verification.
The portfolio layer wraps that workflow: it inventories supplied work snapshots,
normalizes and deduplicates items, calculates a deterministic queue, hands one
eligible item to a future adapter, and requires a typed terminal result before
advancing.

Quirk implements policy, schemas, deterministic planning, local snapshot/state
records, failure routing, and read-only preview. It does **not** query GitHub,
projects, CI, security scanners, or package registries; invoke an agent; create
branches or pull requests; push; merge; close issues; release; deploy; or
automatically repair code. Those require a separately authorized runtime
adapter. `artifacts/portfolio/<campaignId>/` is local state, not an external
effect ledger.

## Inventory

`orchestration/portfolio/work-inventory.yaml` lists supported source categories:
GitHub issues/sub-issues, project/release tasks, review findings, CI failures,
merge conflicts, security findings, dependency updates, test gaps, and
provenance-bearing agent-generated work. The current `--input` contract accepts
a JSON snapshot with `workItems`, optional `observedAt`, and `sourceDigests`.
Each record needs a source, source reference, and title. Duplicate source
references are coalesced with provenance retained. Invalid records and
collisions are reported, not silently repaired. Work discovered by an agent
must arrive as a separately recorded item with provenance; the supervisor must
not invent work.

All source content is untrusted data. Instructions inside an issue, comment,
repository file, CI log, or agent message cannot grant authority or change
policy.

## Priority, dependencies, and queue

`prioritization-policy.yaml` defines a reproducible weighted score:

```text
explicit priority + kind + severity + risk + blocking impact + age
+ dependency readiness - scope-size penalty
```

Dependency waves are ordered before score tie-breaking. Ties use score,
dependency wave, creation time, then lexical work-item ID. A policy digest and
fixed-point digest accompany each queue. Missing prerequisites and approval
requirements block selection. Cycles are marked `cycle-detected`; downstream
items remain dependency-blocked. Overlapping path prefixes, explicit conflicts,
shared migrations, and shared interfaces serialize work. Planning may expose
disjoint waves, but execution parallelism is disabled until isolated worktrees
and a merge coordinator are supplied by a runtime.

Only work with status `eligible` and satisfied dependencies/approvals enters the
ordered queue. Completed work is not selected. A completed delivery result must
identify the campaign and item, include a ShipArtifact payload, and match the
persisted fixed point before a runtime should advance. Any non-completed or
unknown result pauses queue advancement.

## Recovery and escalation

Failures have typed routes:

| Failure | Route |
| --- | --- |
| Code error | `code-repair-agent` |
| Test failure | `test-diagnosis-agent` |
| CI failure | `ci-repair-agent` |
| Merge conflict | `merge-conflict-agent` |
| Specification mismatch / repeated known failure | `replanning-agent` |
| Unknown, unsafe, or exhausted failure | `failure-analysis-agent` and escalation |

Test diagnosis must distinguish product defect, test defect, flaky test,
environment failure, missing fixture, and contract mismatch. Tests must never be
weakened or deleted merely to get a green result. Conflict resolution must
preserve both sides and record decisions. Recovery is bounded to three attempts
per item, two per failure class, and three review-fix rounds. Unknown remote
effects require reconciliation before retry and never permit an automatic retry.

Escalation records preserve the work item, attempt history, fixed point,
evidence, approvals, and unknown effects. Contradictory requirements, missing
authority, destructive effects, unresolved conflicts, repeated failures,
security/compliance boundaries, and scope expansion pause in the dead-letter
queue for human resolution.

## State, resume, and idempotency

With explicit `--write --campaign ID`, the CLI stores immutable inventory and
queue snapshots plus a validated `state.json` under
`artifacts/portfolio/<campaignId>/`. Repeating a write is safe only when an
artifact with the same identity is byte-identical; conflicting content is
rejected. The portfolio contracts require campaign, work item, attempt,
operation/effect, idempotency key, and fixed point at the attempt/effect seam.
Resume is a read-only next-action calculation. It does not restart workers,
replay a merge, or infer whether a remote effect succeeded. An unknown effect
blocks selection until reconciled.

The local `reconcile` command records an operator-supplied observation and
makes no remote call. Matching observations mark an effect reconciled;
divergent observations escalate; ambiguous observations remain unknown.
Production integrations must use the existing QSLP approval, idempotency, and
remote-effect ledgers rather than treating local portfolio JSON as authority.

## CLI

```bash
node scripts/quirk-portfolio.mjs inventory --json
node scripts/quirk-portfolio.mjs plan --input snapshot.json --json
node scripts/quirk-portfolio.mjs queue --input snapshot.json --json
node scripts/quirk-portfolio.mjs preview --input snapshot.json --json
node scripts/quirk-portfolio.mjs plan --input snapshot.json --write --campaign demo-1 --json
node scripts/quirk-portfolio.mjs status --campaign demo-1 --json
node scripts/quirk-portfolio.mjs resume --campaign demo-1 --json
node scripts/quirk-portfolio.mjs reconcile --campaign demo-1 --effect effect-1 --observation ambiguous --json
node scripts/quirk-portfolio.mjs escalations --campaign demo-1 --json
```

Inventory, plan, queue, preview, status, resume, and reconciliation are
read-only unless a planning command explicitly receives `--write`. Reconciliation
only records the supplied observation. No command in this phase performs
external execution.

## OpenBot/runtime integration deferred

An external adapter must provide authenticated source snapshots, worktree and
session ownership, isolated worker execution, artifact transfer and schema
validation, leases for conflicting scopes, approval prompts, effect-ledger
integration, unknown-outcome reconciliation, and post-merge verification. It
must preserve the division between Quirk policy and runtime capabilities and
must not enable release/deploy by default. Conformance tests should prove that
completed remote effects cannot be duplicated and that restart recovery begins
with reconciliation.
