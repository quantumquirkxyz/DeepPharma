# Work Items And Release

Load this reference for Process steps 5, 8, and 9. Repository authority boundaries in `docs/reference/agents/index.md` and the owning workflow Skills take precedence.

## Campaign Issue And Child Issues

Before tracker mutation, invoke `work-item-router`, read `docs/reference/agents/index.md`, `work-item-format.md`, tracker configuration, and current project/issue state. Use `issue-operations` for duplicate detection, exact effect planning, mutation, and read-back. A broad request to run QSLP does not replace the approval required for each issue write.

Create or reconcile one campaign parent Issue containing:

- Campaign ID, profile/scope digest, repository fixed point, and inventory count/digest.
- Campaign objective, review/research method, budget, acceptance criteria, risk, and release/rollback plan.
- One checklist row per Skill with disposition, operation ID, evidence references, and child Issue/PR links where applicable.
- Dependency order, blockers, current state, next owner, and exact next action.

Preserve the canonical work-item metadata shape from `docs/reference/agents/work-item-format.md` and validate against `.agents/skills/platform/schemas/work-item-metadata.schema.json`. Do not invent labels, projects, milestone, risk, priority, or release-train values; use configured vocabulary or leave them absent.

Use `to-spec`/`to-tickets` to make child Issues for `adopt`/`improve` dispositions. Each child Issue must contain one independently reviewable scope: Skill ID/path and baseline digest, research evidence, rationale, exact files, acceptance criteria, dependencies/blockers, non-goals, test plan, risks, rollback, and verifier. Do not create edit tickets for evidence-backed `no-change`, `defer`, or `reject`; retain those decisions in the campaign parent. Do not group unrelated Skill updates into a mega-issue.

Before implementation, reconcile the Issue and current `main`; preserve dirty/unrelated changes. Create a dedicated branch from the verified `main` revision for each child Issue. The approved child Issue is the implementation brief; use `implement` and keep changes on its declared paths. If the repository changes or the plan's source digest drifts, pause and refresh the affected analysis and approvals before editing.

## Commit, Publish, Review, Ship

`implement` owns scoped local edits and commits. Commit messages are English and conventional; make one narrow commit per independently reviewable logical change, not one commit per trivial line. Record the commit SHA, changed paths/digests, validation, and owning Skill operation. Do not let an implementation worker push, open a PR, merge, or close an Issue.

After all local gates pass on the exact SHA, use `publish-open-pr` for the separately approved push and PR creation. Use `pr-operations` for duplicate detection, PR inspection, evidence-backed updates, and provider-state reconciliation. The PR must link parent and child Issues, summarize Skill-level decisions, list commit SHAs, test evidence, generated projections, limitations, and release impact.

Run `review-pr` independently on the current PR SHA, covering Standards and Spec axes. For findings, use `plan-review-fixes` and `implement-review-fixes` through `review-fix-loop`; validate each repair, push only with exact approval, and re-review the new SHA. Cached checks, stale reviews, worker self-review, or transcript-only claims do not pass. After both review axes are clean, `ship-subissue` owns the separately approved merge and child Issue completion. Reconcile merge SHA and Issue state before starting the next dependent child.

## Version And Release Synchronization

Before changing release metadata, read `docs/how-to/release.md` and `docs/how-to/generated-views.md`; use `lockfile-maintenance` for canonical skill hashes and the documented generators for projections.

After every selected child update is merged, establish a fresh release fixed point and assemble one immutable candidate. For every changed Skill, update its declared version according to compatibility impact and refresh its canonical lock hash. Determine bundle SemVer separately under the release policy. Update the canonical release files required by this repository:

- `VERSION`, `CHANGELOG.md`, `package.json`, `registry.yaml`, `skills.json`, README version badge, and `.claude-plugin/plugin.json`.
- Provenance and Skill-map documentation when Skills are added, renamed, retired, or routing changes.
- Generated projections from their canonical generators: lockfile, catalogs, `llms.txt`, marketplace/site data, runtime manifests, agent cards, skill graph, and Skill I/O index as applicable.

Use the generated-view guide; never edit projections directly. Put notes in `Unreleased` while preparing work, then move them into the dated version section for the release candidate. A pure documentation-only change may qualify for the documented no-version exception; do not use an exception to hide Skill behavior, metadata, or routing changes. Record the rationale and validate the repository's release-metadata policy.

Before release, require the full applicable repository gate, version consistency, lock/projection drift checks, behavioral and prompt evaluations, and a current independent review of the exact merged candidate. Use `release-management` to produce the release decision/candidate with owner, exact commit/digest, approvals, CI evidence, provenance/attestation, SBOM/VEX, rollback posture, and required rollout/canary evidence. Missing required evidence blocks release; never fabricate runtime/deployment or signing evidence for a Skills bundle.

Only after exact release approval, invoke the release owner to create/reconcile the `v<version>` tag and provider release. Validate tag target, release notes/assets, provider receipt, and candidate digest. Push of a branch, tag publication, release, issue closure, and deployment are separate effects. Deployment/operations Skills are conditional and require separate explicit scope/approval; do not deploy merely because a release was cut.

If every Skill is evidence-backed `no-change` and no candidate exists, do not manufacture a version bump or empty tag. Record `release-not-required` with the evidence and complete only if the requested campaign scope allows an assessment-only outcome; otherwise remain blocked for the explicit release policy decision.
