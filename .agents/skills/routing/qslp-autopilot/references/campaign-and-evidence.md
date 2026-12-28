# Campaign And Evidence

Load this reference when establishing scope/fixed point, writing the campaign artifact, or checking completion. The authoritative schemas are `schemas/qslp/qslp-campaign.schema.json` and `schemas/qslp/qslp-common.schema.json`.

## Fixed Point And Scope

For `all-skills`, run `scripts/skill-inventory.mjs` and use its stable sorted `entries` list as the sole QSLP inventory authority. Each entry contributes its canonical path, `skillId`, kind (`bundle`/`platform`), and SHA-256 digest. Exclude flat aliases, symlink compatibility views, and generated catalogs. Platform entries remain in the inventory and must be explicitly classified; they are not silently dropped. Record the `schema_version`, inventory artifact ID/digest, total/bundle/platform counts, repository identity, revision, working-tree digest, relevant policy and tool/Skill versions, lock/projection state, and capture time.

`validate-skills` may report a different count because it validates the executable bundle subset. This is not a second QSLP inventory. The campaign must include an inventory reconciliation record listing the difference, excluded paths, classification reason, and validator evidence. A missing reconciliation is `BLOCKED`.

The QSLP `scope` must contain `kind`, unique `skillIds`, and `scopeDigest`; include `skillPaths` and `mode` when applicable. The all-skills scope digest commits to the full inventory, not only Skills selected for edits. Every in-scope Skill appears exactly once in `payload.skillDecisions`. Every selected update references a stable per-Skill `operationId`; each retry gets a new `attemptId`; each mutation gets a separate `effectId`.

## Campaign Artifact

Emit a schema-valid `QslpCampaignArtifact` with:

- Envelope: `schemaVersion: "1.0"`, `protocol: "QSLP"`, `artifactType: "qslp-campaign"`, stable artifact/trace/campaign/operation identities, schema-defined `state` and `status`, fixed point, provenance, policy, approvals, checks, evidence, limitations, blockers, next action, `noFalsePass`, producer, owner, next consumer, source artifacts/digests, timestamps, and expiry.
- Payload: `scope`, `objective`, complete `skillDecisions`, finite `budgets` (`maxSteps`, `maxRetries`, `timeoutMs`), acceptance criteria, approvals, evidence, and limitations.
- Each Skill decision: `skillId`, one schema-defined disposition, concise evidence-backed rationale, and evidence IDs. Link larger research/review/implementation outputs rather than embedding transcripts.
- Every check: kind, invoked Skill/tool capability, authority, timestamps, status, fixed point, evidence references, and limitations. `passed`, `failed`, `skipped`, `unavailable`, and `unknown` remain distinct.
- `noFalsePass`: all four controls must be true: missing is non-pass, unknown is non-pass, independent verification is required, and remote effects require observation.

Keep the campaign artifact bounded. Store claim ledgers, worker findings, diffs, test output, review records, and release evidence in their owning artifacts/files; link them by immutable IDs and digests.

## Budget Model

Declare campaign budgets before scheduling work. Derive finite `maxSteps` from the fixed inventory and planned work rather than choosing a number after seeing failures:

`maxSteps = fixed campaign phases + (per-Skill assessment/research/decision steps × N) + (implementation/verification/publication steps × M) + release steps`

`N` is the number of in-scope Skills; `M` is the number of selected child Issues. Record the factor values and derivation in the artifact. Set `maxRetries` to at most two retries per eligible transient node, capped by the declared total; never retry authorization, validation, injection, or `OUTCOME_UNKNOWN` failures blindly. Set `timeoutMs` to the available active segment budget. `maxIterations: 512` bounds one skill-processing loop; if inventory/required work exceeds it, checkpoint and resume as a new attempt without dropping rows or extending the active budget.

On exhaustion, stop scheduling effects, write the checkpoint, and return a resumable non-complete state. A new continuation may declare a new budget only after validating the prior checkpoint and any required approval. Do not hide the budget change or mutate a running budget.

## Evidence And Completion

Evidence must identify authority, status, fixed point, scope, evidence references, limitations, and observed time. Research records distinguish source fact, interpretation, decision, and unknown. Implementation evidence identifies source/candidate digests and exact paths. Verification is independently produced and tied to the exact candidate. Provider evidence records before/after or receipt identifiers.

State/status are schema-controlled. Successful completion uses `state: COMPLETED` and `status: COMPLETE`. Approval waits and resumable blockers use non-complete states. Use `OUTCOME_UNKNOWN` for uncertain external effects; use `STALE` when a required input changed; use `VALIDATION_FAILED` when an acceptance check failed; use `BLOCKED` when capability/approval/evidence is missing. Always provide a named owner and actionable next step when incomplete.

Campaign completion requires all of the following:

1. Inventory count, IDs, paths, and digests reconcile to the current fixed point; each Skill has one disposition and complete review/research evidence.
2. Every selected improvement is linked to its Issue, plan, implementation, narrow commit, independent verification, clean PR review, and shipping receipt. No selected update is skipped or stale.
3. Skill versions, bundle version, changelog, lock, generated projections, and release candidate agree and pass current repository policy/gates.
4. Every external effect is individually approved and reconciled. If a release was produced, tag/release evidence matches the exact candidate and post-release checks pass. If no release was warranted, the evidence-backed decision is explicit and allowed by the requested objective.
5. No unresolved critical/high blocker, unknown effect, stale artifact, missing owner, or unverified claim remains.

A parent Issue remaining open, an unfinished child PR, a missing verifier, or a release approval wait is not `COMPLETE`.
