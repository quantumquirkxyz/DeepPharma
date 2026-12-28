# Agent Skills Index

This repo uses the repository-local quirk Skills bundle in `.agents/skills/`. `.claude/skills/` is the compatibility symlink view pointing to the same canonical skills. `.agents/adr/` holds architecture decision records. This index is the operating map for the bundle and the first stop after `work-item-router` for any work-item or review flow.

```mermaid
flowchart TD
    A[work-item-router] --> PF[engineering-preflight]
    PF --> B[triage]
    A --> N[worktree-swarm]
    A --> P[parallel-issue-fleet]
    B --> C[to-spec]
    B --> D[to-tickets]
    B --> E[review-pr]
    B --> F[plan-review-fixes]
    B --> G[implement-review-fixes]
    B --> H[publish-open-pr]
    B --> I[ship-subissue]
    B --> J[ask-to]
    C --> K{conflicted?}
    K -->|yes| L[resolving-merge-conflicts]
    L --> E
    K -->|no| M[normal flow]
    E -->|findings| F
    F --> G
    G --> E
    E -->|clean| I
    N --> M
    P --> M
```

## Work item flow

- `work-item-router` reads this index first before any spec, ticket, project board, or publication flow.
- `triage` uses the same index when classifying issues and PRs into durable states.
- The canonical software-changing route is `engineering-preflight -> grill-with-docs -> automatic-refinement -> architecture/design (or approved not-applicable) -> to-spec -> to-tickets -> implement -> gates -> publish-open-pr -> trunk-based guard -> review-pr/review-fix-loop -> ship-subissue -> release-management -> deployment -> observability/sre`. The preflight records requirement -> architecture/design -> QA/security/operations -> implementation -> gates -> review -> release trace and is mandatory; stale, blocked, expired, or missing preflight cannot bypass into a downstream skill.
- `CLEAR_SPEC` is a valid semantic bypass: after software classification it runs `engineering-preflight -> to-spec` without forcing grilling. The preflight classifies intent/risk and may consume existing requirements evidence; it does not structurally depend on requirements or to-spec. Contextual engineering capabilities are declared as `capabilityRequirements`, not universal dependencies. `to-spec` and `to-tickets` use the issue tracker configuration and canonical work-item format documented here. `to-tickets` rejects missing refinement or architecture/design handoffs.
- `review-pr`, `plan-review-fixes`, `implement-review-fixes`, `publish-open-pr`, and `ship-subissue` preserve the same metadata contract. `implement` creates validated local commits only; `publish-open-pr` owns remote push and PR creation; release-management owns approval and hands off to deployment.
- `ask-to` is the user-facing route selector after `engineering-preflight` and governance preflight. Documentation, research, and hotfix exceptions require an explicit rationale, approver, expiration, and post-change verification.
- If a PR branch is conflicted while review or repair is in progress, branch-state resolution belongs to `resolving-merge-conflicts` before review or shipping resumes.
- `worktree-swarm` is opt-in only. It validates a batch of open GitHub issues, creates isolated local worktrees, and launches local agents in parallel; each delegated item follows the implementation/review/publication/shipping handoff loop without granting push, PR, merge, or issue-close authority.
- `parallel-issue-fleet` is the opt-in Core Flow dispatcher between `to-tickets` and `implement`. It consumes the ticket DAG, executes only the claimable wave with bounded isolated workers, and stops at `awaiting-land` before dependent waves unless an integration branch was explicitly approved. It does not inherit publication, review, merge, or issue-close authority.

## Lifecycle authority and handoff rules

The workflow is a sequence of bounded authorities, not a single permission to perform every downstream action. Every handoff must carry a current fixed point, source and scope identity, validation evidence, status, and explicit `nextConsumer`. A stale, blocked, partial, or outcome-unknown artifact cannot be promoted by inference.

| Boundary | May mutate | Must not mutate | Handoff condition |
|---|---|---|---|
| Governance and routing | None by default; may read repository and tracker context | Source files, commits, pushes, PRs, merges, issue closure | Current routing/preflight artifact selects the next consumer. |
| Planning and ticketing | Durable local planning docs; approved specs/tickets in the tracker | Implementation files or branches | Scope, acceptance criteria, dependencies, and metadata are explicit. |
| Implementation | Local files, tests, branches, and commits | Remote push, PR creation, merge, issue/project completion | `ImplementArtifact` records the exact validated commit and branch. |
| Parallel dispatch | Approved worktrees, local branches, and worker processes | Push, PR creation, merge, issue closure | Every worker returns a validated artifact; dependent waves wait at `awaiting-land`. |
| Publication | Push the prepared branch and create one PR | New/amended commits, review fixes, merge, issue closure | Mandatory gates pass on the exact pushed SHA; hand off to `review-pr`. |
| Review and repair | `review-pr`/`plan-review-fixes` may publish review evidence; `review-fix-loop` may apply and push a bounded repair revision for an existing PR | Merge or issue closure | Both Standards and Spec axes are clean at the current revision. |
| Shipping | Merge PR, update project/issue state, close the issue, then delete the branch after verification | Code changes, new commits, pushes, review repairs | Merge SHA and downstream mutations are verified or reconciled. |
| Release and operations | Release promotion, deployment, rollback, and production changes only with their environment approvals | Rewriting the reviewed source or bypassing release evidence | Release, deployment, and operations artifacts form a verified chain; failures return to the owning predecessor. |

The canonical post-implementation sequence is `implement -> publish-open-pr -> review-pr`. Findings enter `review-fix-loop`; a clean two-axis review enters `ship-subissue`. `release-management -> deployment -> observability/sre` is conditional on runtime delivery and begins only after the shipping handoff. Documentation, research, and local-only maintenance may stop earlier when their declared scope and evidence say so.

For the detailed operational procedure, read [Workflow Guide](../../how-to/workflows.md). For the metadata shape consumed across these handoffs, read [Work item format](work-item-format.md).

The runtime-neutral delivery control-plane definitions, preview-only commands,
role boundaries, and future adapter status are documented in the
[delivery control plane reference](delivery-control-plane.md). The preparation
workflow remains separate from this bounded ticket-to-post-merge workflow.
Repository-wide inventory, deterministic queueing, failure routing, escalation,
and local checkpoint boundaries are documented in the
[portfolio orchestration reference](portfolio-orchestrator.md); runtime
collection and execution remain deferred.

## Configuration docs

| Document | Purpose |
|---|---|
| [quirk method](../../explanation/quirk-method.md) | Method vocabulary and quality bar |
| [Provenance](../../explanation/provenance.md) | Origin, redesign, retired names |
| [Issue tracker](issue-tracker.md) | Tracker configuration |
| [Work item format](work-item-format.md) | Metadata shape for specs, tickets, PRs |
| [Domain docs](domain.md) | Domain vocabulary layout |
| [Triage labels](triage-labels.md) | Triage label vocabulary |
| [Conflict matrix](conflict-matrix.md) | Skill conflict and sequencing reference |
| [Skills map](skills-map.md) | Full skills inventory |
| [Skill inventory](skill-inventory.md) | Stable references to generated inventory and integrity sources |
| [Engineering evolution roadmap](engineering-evolution-2026.md) | Evidence-led skill evaluation, security, and harness improvements |
| [Strategic implementation plan](strategic-implementation-plan-2026.md) | Phased work packages, test gates, dependencies, migration and rollback |
| [Implementation status](implementation-status-2026.md) | Evidence-backed progress, unverified changes, and remaining gates |
| [Slash command map](slash-command-map.md) | Flat alias map |
| [Skill templates](skill-templates.md) | Artifact templates map |
| [Adoption guide](../../how-to/adoption.md) | Installation and sync |
| [Installation options](../../how-to/installation-options.md) | Prompt-assisted and direct sync installs, managed bundle, and verification |
| [Agent engineering methodologies](../../explanation/agent-engineering-methodologies-2026.md) | Harness, loop, graph, context, memory, security and evaluations |
| [Stack matrix](stack-matrix.md) | Stack-specific skills |
| [Skill style guide](../../how-to/skill-style.md) | Editing and authoring rules |
| [Release checklist](../../how-to/release.md) | Pre/post-release gates |
| [Generated views](../../how-to/generated-views.md) | Registry-derived catalogs, projections, and compatibility views |
| [Multi-agent protocol](multi-agent-protocol.md) | Multi-session handoff rules |
| [Provenance inventory](provenance-inventory.md) | Provenance records |
