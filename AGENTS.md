# DeepPharma Agent Guidance

## Agent skills

### Issue tracker

Issues and pull requests are managed in GitHub Issues using the `gh` CLI. See `docs/reference/agents/issue-tracker.md`.

### Triage labels

Use the canonical labels plus custom labels: `bug`, `enhancement`, `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`, `security`, `documentation`, `priority-high`, `priority-low`, `testing`, and `performance`. See `docs/reference/agents/triage-labels.md`.

Never finish work as one commit when there are two or more independently reviewable logical units.
 A single commit is allowed only for one inseparable unit and must record the rationale.
 Commit messages must be English and conventional. Commit, push, PR creation, merge, issue
 closure, and release are separate effects with separate approvals and checkpoints. Validate
 the exact commit before push; exact commit before push is a hard revision fence. Reconcile
 unknown commit/push results by operationId, branch, and SHA; never blindly retry.

### Domain docs

This is a single-context repository using root `CONTEXT.md` and `docs/decisions/`. See `docs/reference/agents/domain.md`.
