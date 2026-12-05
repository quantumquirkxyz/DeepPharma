# Issue Tracker

## Tracker

GitHub Issues in `quantumquirkxyz/DeepPharma` are the issue tracker for this repo. Use the `gh` CLI with the explicit repository when a command is run outside this checkout.

## Workflow

- Create and update issues with `gh issue` only when the governing skill and user approval authorize the mutation.
- Publish linked work items in issue order when a skill expects tracker-backed handoff.
- Use `gh pr` for PR publication and review metadata when a skill hands off to code review or shipment.
- Do not treat pull requests as a general request surface unless a skill explicitly says so.

## Label vocabulary

Preserve and use these canonical labels exactly: `bug`, `enhancement`, `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, and `wontfix`. Additional repository labels may be used only when justified by the applicable work-item contract.

## Native GitHub issue metadata

Use the canonical shape from `work-item-format.md` for the issue sidebar and development linkage. Supported mutation surfaces include assignees, labels, milestones, project membership, parent/sub-issues, blocked-by/blocking relationships, and issue-linked development branches. Verify generic related-issue references with the available GitHub API/UI; do not fabricate unsupported mutations.

## Defaults

- Specs default to `spec` and `ready-for-agent` when those labels are required by the publishing skill.
- Tickets default to `ready-for-agent` plus justified area or priority labels inherited from the source spec.
- Keep assignees, labels, milestones, project items, relationships, development branches, and Project fields aligned with the canonical work-item format.

## Wayfinding operations

- `to-spec` publishes one spec issue after refinement and architecture/design (or approved not-applicable) handoff.
- `to-tickets` publishes tracer-bullet tickets with explicit blockers and architecture/design provenance.
- `implement` creates validated local commits only; it does not push or create PRs.
- `publish-open-pr` publishes a prepared local branch as a PR and hands it to the trunk-based guard.
- `ship-subissue` merges a clean subissue PR and closes the linked issue when needed, then hands the reviewed commit to release-management.
- `release-management` requires explicit approval and release-candidate provenance, owner, rollback, canary, and CI gates before handing off to deployment.
