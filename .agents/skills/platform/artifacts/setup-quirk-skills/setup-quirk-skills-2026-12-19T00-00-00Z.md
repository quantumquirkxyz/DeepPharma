# Setup Quirk Skills Artifact

- **Operation ID:** `setup-quirk-skills-2026-12-19T00-00-00Z`
- **Repository:** `quantumquirkxyz/DeepPharma`
- **Provider:** GitHub Issues
- **Permission:** `ADMIN`
- **Approval:** Explicit user approval received for GitHub, the custom labels, and the proposed file changes.
- **Idempotency:** Reconciled the existing setup; no duplicate configuration blocks were created.

## Labels

Canonical: `bug`, `enhancement`, `needs-triage`, `needs-info`, `ready-for-agent`,
`ready-for-human`, `wontfix`.

Custom: `security`, `documentation`, `priority-high`, `priority-low`, `testing`,
`performance`.

## Domain layout

Single-context: root `CONTEXT.md` and `docs/decisions/`.

## Generated projections

- `AGENTS.md`
- `docs/reference/agents/issue-tracker.md`
- `docs/reference/agents/triage-labels.md`
- `docs/reference/agents/domain.md`

## Rollback

Restore the modified documentation files to their pre-operation contents and
remove this artifact. No GitHub labels or issues were mutated.

## Validation

GitHub repository identity, issue availability, domain layout, and label
consistency were validated.
