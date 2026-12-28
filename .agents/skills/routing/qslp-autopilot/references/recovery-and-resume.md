# Recovery And Resume

Load this reference for campaign checkpoints, interruptions, stale sources, failed workers, or uncertain effects.

## Checkpoint Record

Append a checkpoint after each per-Skill operation and each effectful boundary. Record:

- `campaignId`, `traceId`, checkpoint sequence, timestamp, owner, and canonical status.
- Scope digest and current fixed point, including every changed source digest and relevant generated-view state.
- Completed Skill IDs and their dispositions; selected operation IDs; exact next Skill/phase/node.
- Research/plan/implementation/verifier artifact references and digests, tests run/skipped, and unresolved limitations.
- Parent/child Issue IDs, branch/base, commit SHAs, PR IDs/current SHAs/review state, and release candidate/tag/release receipt where present.
- Budget declared/spent/remaining, active/expired leases, retries, and reason for suspension.
- Per-effect intent, approval reference/expiry, idempotency key, observed outcome, and reconciliation status.
- Blockers with severity, owner, required authority/capability/evidence, and exact next safe action.

Checkpoints are append-only. A continuation links to the last checkpoint and has a new attempt ID. Never overwrite prior decisions or erase an uncertain outcome.

## Resume Protocol

1. Read the last checkpoint and revalidate its artifact schema, ownership, scope digest, and source digests.
2. Recompute the live canonical inventory and compare every baseline/candidate hash. Recheck branch base, issue/PR state, and release provider state as applicable.
3. Revalidate approvals for exact effect, path/resource, digest, target, approver, and expiry. Any drift or expired approval returns to `awaiting-approval`/`BLOCKED`; do not inherit approval.
4. Reconcile every intent with uncertain outcome against the authoritative source before scheduling work. If absence cannot be proven, leave `OUTCOME_UNKNOWN` and stop that effect; do not retry it.
5. Rebuild the affected graph nodes and re-run independent verification for evidence whose inputs or dependencies changed. Do not invalidate unaffected evidence unnecessarily.
6. Resume at the exact next eligible node under a newly declared finite budget. Preserve old budget accounting and link the continuation attempt.

## Failure Handling

| Condition | Action | Campaign result |
|---|---|---|
| Source, branch, Issue, or PR revision changed | Mark dependent evidence/approval stale; refresh inventory and replan affected nodes | `STALE`, then resumable after reconciliation |
| Subagent/tool unavailable or lease expires | Quarantine incomplete output; stop implementation; record capability and required next action | `BLOCKED` |
| Acceptance check fails | Preserve failing evidence; create a bounded repair plan and fresh attempt | `VALIDATION_FAILED` until independently reverified |
| Provider call returns ambiguous result | Query authoritative provider by stable operation/resource identity; if unresolved, do not repeat | `OUTCOME_UNKNOWN` |
| Budget exhausted or turn ends | Stop new nodes; append complete checkpoint; leave next action and owner | resumable non-complete status |
| Conflicting research or worker claims | Preserve both claims and source evidence; request independent adjudication or mark unknown | `investigate` or `BLOCKED` |
| Approval denied or expired | Do not perform effect; record decision, scope, actor, and next authorized route | `BLOCKED` |

Do not interpret a worker timeout as failure of a side effect until its effect state is reconciled. Do not restart an unchanged failing loop; change the approach and create a linked attempt.
