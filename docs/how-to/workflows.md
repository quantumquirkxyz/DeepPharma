# Workflows — Workflow Guide

> Complete documentation of the workflows in the quirk Skills repository.  
> Skill names and code are presented in English. All explanatory content is in English.

---

## Table of Contents

1. [Overview](#overview)
2. [Standard feature flow](#standard-feature-flow)
3. [Bug fix flow](#bug-fix-flow)
4. [Operations flow](#operations-flow)
5. [Work-items governance preflight](#work-items-governance-preflight)
6. [Routing and clarification](#routing-and-clarification)
7. [Specification and tickets](#specification-and-tickets)
8. [Implementation](#implementation)
9. [Review and repair](#review-and-repair)
10. [Shipping](#shipping)
11. [Alternative entry points](#alternative-entry-points)
12. [Branch conflict resolution](#branch-conflict-resolution)

---

## Overview

The `quirk` method prescribes: **clarify before building**, **preserve context**, **divide work into claimable slices**, **review against the Standards and Spec axes separately**, **repair with an explicit plan**, and **merge only with clean evidence**.

The workflows are designed to move work from ambiguous intent to validated delivery without losing context, expanding scope, or hiding risks.

### Runtime-neutral delivery control plane (experimental opt-in)

The conventional skills workflow is the default. Portfolio planning, the
software-delivery graph, graph execution, and parallel fleet workers never
replace direct skill invocation unless the caller explicitly selects the
experimental mode and supplies the required approvals.

The declarative delivery control plane separates preparation from delivery:

- **Preparation** remains `work-item-router → engineering-preflight → ask-to → grill-with-docs → context-pack → to-spec → to-tickets → make-project`.
- **Delivery** starts only from an executable ticket: `implement → verify → publish-pr → review → (plan fixes → implement fixes → approved republish → re-review, bounded to 3 rounds) → approval → ship → post-merge-verification`.

The definitions live under `orchestration/`. Role and effect contracts are
declarative; `scripts/compile-workflow.mjs` validates references and emits a
deterministic manifest. `scripts/quirk-delivery-orchestrator.mjs` supports
`validate`, `plan`, `preview`, `checkpoint`, `status`, and a fail-closed
fixed-point `resume` check. Preview does not invoke agents or mutate a
repository, branch, issue, PR, release, or deployment. Checkpoint/status/resume
are local bookkeeping only; they do not execute or recover an agent.

```bash
npm run workflow:compile
npm run workflow:validate
node scripts/compile-workflow.mjs --workflow software-delivery --json
node scripts/quirk-delivery-orchestrator.mjs preview --ticket ticket.json
```

Remote effects (push, PR creation, review publication, merge, issue closure,
release) require approval contracts. Deploy is forbidden unless separately
configured. Unknown outcomes must be reconciled before retry; ticket text is
untrusted data and cannot grant authority. Adapter manifests for OpenBot,
OpenCode, OpenHands, Claude Code, Codex, Cursor, and generic CLI are capability
placeholders only: no runtime integration is implemented or claimed. See
[delivery control plane](../reference/agents/delivery-control-plane.md).

Use `QUIRK_WORKFLOW_MODE=portfolio` only for explicit portfolio planning or
checkpoint work. The default mode is `conventional`, which follows
`standard-feature.yaml` and the canonical sequential skill flow.

### Guiding Principles

| Principle | Description |
|---|---|
| **Context before action** | Build a fresh context pack before broad work. Prefer repo docs, ADRs, issue tracker state, and direct code evidence over memory. |
| **Questions before commitments** | Use `grill` or `grill-with-docs` when work is ambiguous. Decisions are made with the user, not guessed. |
| **Artifacts over vibes** | Specs, tickets, PR bodies, review plans, implementation notes, ADRs, and handoffs must be durable so another agent can consume them afterward. |
| **Vertical slices over horizontal dumps** | Tickets should be narrow, end-to-end paths through behavior, validation, and delivery. |
| **Measurement before repair** | `review-pr` measures Standards and Spec separately. `plan-review-fixes` plans. `implement-review-fixes` executes. `ship-subissue` ships. |
| **Branch state before repair** | If a PR branch is in conflict, resolve that branch state issue first with `resolving-merge-conflicts`, then return to review and repair. |
| **Repo-local specialization** | Each project owns its own domain language, tracker configuration, commands, and risk boundaries. |
| **Close on uncertainty** | Missing fixed points, obsolete plans, unclear issue traceability, unresolved blockers, and skipped validation must be surfaced. |

### Lifecycle boundaries and handoffs

Each phase must return a durable result with its fixed point, validation evidence, status, and `nextConsumer`. A handoff transfers responsibility; it does not silently authorize the next phase's side effects. “Read-only” means that the checkout, tracker, and remote repository are unchanged. “Local mutation” means that files, branches, worktrees, or commits may change locally, but nothing is pushed or merged. “Remote publication” means that a branch, PR, review, or comment may be created or updated. “Shipping” means merging, changing project or issue state, closing an issue, or deleting a branch.

| Phase or skill group | Default boundary | Required handoff |
|---|---|---|
| `work-item-router`, `engineering-preflight`, `ask-to` | Read-only routing and eligibility checks | A current routing or preflight artifact names the next skill; missing, stale, blocked, or expired evidence stops the flow. |
| `grill-with-docs`, `to-spec`, `to-tickets` | Clarification may update local documentation; specification and ticket skills may publish tracker artifacts | The next consumer receives the approved scope, acceptance criteria, dependencies, and canonical metadata. |
| `implement` | Local repository mutation: code, tests, and validated commits; never push, open, or merge a PR | `ImplementArtifact` identifies the exact branch and commit SHA for `publish-open-pr`. |
| `worktree-swarm`, `parallel-issue-fleet` | Approved local worktrees, branches, and workers only; workers never push, open PRs, merge, or close issues | Each worker returns a validated implementation artifact; dependency waves stop at `awaiting-land` until the standard publication/review/shipping loop lands them. |
| `publish-open-pr` | Remote publication: push the prepared branch and create one PR; never create commits, fix findings, merge, or close issues | A real pushed commit SHA and PR identity hand off to `review-pr`. |
| `review-pr`, `plan-review-fixes` | Read-only review/planning; when a PR is targeted, they may publish findings or a repair-plan comment, but do not edit, commit, push, or merge | Findings remain split into Standards and Spec axes; clean findings hand off to `ship-subissue`, otherwise use `review-fix-loop`. |
| `review-fix-loop` and `implement-review-fixes` | A bounded repair loop may apply scoped fixes through the implementation handoff and push the resulting repair revision for the existing PR; neither skill merges or closes | Re-review the same fixed point after each repair; only a clean two-axis review hands off to `ship-subissue`. |
| `ship-subissue` | Shipping mutation: merge the reviewed PR, update project/issue state, close the linked issue, and delete the branch only after reconciliation | A verified merge and release-candidate evidence hand off to `release-management` when production delivery is in scope. |
| `release-management`, `deployment`, `observability` | Release and operations planning are side-effect-free by default; production promotion or rollback requires its own environment authority | `ReleaseCandidateArtifact` → `DeploymentArtifact` → `OperationsArtifact`; failed or missing evidence returns to the owning predecessor. |

The normal sequence is therefore **preflight → clarify/specify → ticket → implement → publish → review → repair if needed → ship**. Release, deployment, and operations are a conditional post-ship handoff for changes that are intended to reach a runtime environment; they are not implied by every documentation-only or local-only change. A phase must stop and report `blocked`, `stale-input`, `validation-failed`, or `outcome-unknown` rather than advancing on an unverified result.

---

## Standard feature flow

This is the canonical flow for new feature work. It follows the quirk method from initial clarification to validated delivery.

### Flowchart

```mermaid
flowchart TD
    A[engineering-preflight] --> B[ask-to]
    B --> C[grill-with-docs]
    C --> D[to-spec]
    D --> E[to-tickets]
    E --> F[implement]
    F --> G[publish-open-pr]
    G --> H[review-pr]
    H --> I{findings?}
    I -->|yes| J[review-fix-loop]
    J --> H
    I -->|no| K[ship-subissue]
```

### Sequence diagram

```mermaid
sequenceDiagram
    participant U as User or AI agent
    participant E as engineering-preflight
    participant A as ask-to
    participant G as grill-with-docs
    participant S as to-spec
    participant T as to-tickets
    participant I as implement
    participant P as publish-open-pr
    participant R as review-pr
    participant F as review-fix-loop
    participant M as ship-subissue

    U->>E: Submit software-changing request
    E->>A: Record requirements, risks, and evidence needs
    A->>G: Route to plan sharpening
    G->>S: Publish spec
    S->>T: Split into tickets
    T->>I: Choose sequential implement or an approved parallel issue fleet
    I->>P: Open PR
    P->>R: Review PR
    R-->>F: If corrections needed
    F->>R: Re-review until clean
    R-->>M: When clean
```

### Flow steps

| Step | Skill | Purpose | When to use it | What it produces | What comes next |
|---|---|---|---|---|---|
| 1 | `engineering-preflight` | Classify software work, risks, required evidence, and route eligibility | Before any software-changing flow | Preflight record | `ask-to`, or `to-spec` for a clear existing spec |
| 2 | `ask-to` | Route to the next correct step | When routing is ambiguous or the request is not a claimed work item | Routing decision | `grill-with-docs` |
| 3 | `grill-with-docs` | Sharpen plans through interview | When work is ambiguous and a codebase exists | Updated documentation + sharpened plan | `to-spec` |
| 4 | `to-spec` | Convert conversation into a published spec | After clarification | Spec published in the issue tracker | `to-tickets` |
| 5 | `to-tickets` | Split plan into tracer-bullet tickets | After the spec | Claimable and blocked tickets | `implement` or `parallel-issue-fleet` |
| 6a | `implement` | Implement one work item | When sequential execution is sufficient | Implemented code + tests + validated local commit | `publish-open-pr` |
| 6b | `parallel-issue-fleet` | Execute the current DAG wave with isolated workers | When multiple claimable tickets can run concurrently and explicit infrastructure approval exists | FleetRunArtifact + validated issue branches | `publish-open-pr` per branch; land the wave before resuming |
| 7 | `publish-open-pr` | Push the prepared branch and open one PR | After implementation and mandatory gates | Pushed commit SHA + opened PR | `review-pr` |
| 8 | `review-pr` | Review PR against Standards and Spec axes | Always after opening PR | Review findings or clean signal | `review-fix-loop` or `ship-subissue` |
| 9 | `review-fix-loop` | Orchestrate a bounded repair cycle | When review has findings | Plan-repair-execution-review evidence | `review-pr` |
| 10 | `ship-subissue` | Merge clean PR and close linked issue | When review is clean and validation is current | Verified merge + issue/project completion | `release-management` when runtime delivery is in scope, otherwise end of flow |

### Review and repair cycle

If `review-pr` finds issues, the flow enters the repair cycle:

```mermaid
flowchart LR
    A[review-pr] -->|findings| B[plan-review-fixes]
    B --> C[implement-review-fixes]
    C --> D[review-pr]
    D -->|clean| E[ship-subissue]
    D -->|findings| B
```

| Step | Skill | Purpose | What it produces |
|---|---|---|---|
| Plan | `plan-review-fixes` | Convert review findings into a remediation plan | Correction plan published as PR comment |
| Implement | `implement-review-fixes` | Apply the planned corrections | Fixed code |
| Re-verify | `review-pr` | Review PR again | Clean findings or new corrections |

---

## Bug fix flow

This flow focuses on diagnosing and fixing bugs iteratively, ideal for hard-to-reproduce or intermittent failures.

### Flowchart

```mermaid
flowchart LR
    A[engineering-preflight] --> B[ask-to]
    B --> C[diagnosing-bugs]
    C --> D[tdd]
    D --> E[implement]
    E --> F[publish-open-pr]
    F --> G[review-pr]
```

### Flow steps

| Step | Skill | Purpose | When to use it | What it produces | What comes next |
|---|---|---|---|---|---|
| 1 | `engineering-preflight` | Classify the software change and its risks | Before diagnosis or implementation | Preflight record | `ask-to` or `diagnosing-bugs` |
| 2 | `ask-to` | Route to the fix flow | When a bug is reported and routing is ambiguous | Routing decision | `diagnosing-bugs` |
| 3 | `diagnosing-bugs` | Diagnostic loop for hard bugs | When the bug is intermittent, ambiguous, or hard to reproduce | Diagnosis with reproduction | `tdd` |
| 4 | `tdd` | Test-driven development | When a diagnosis exists | Failing tests + solution design | `implement` |
| 5 | `implement` | Implement the fix | When failing tests exist | Implemented fix | `publish-open-pr` |
| 6 | `publish-open-pr` | Open PR | After implementation | Pull request | `review-pr` |
| 7 | `review-pr` | Review PR | Always | Findings or clean signal | `review-fix-loop` or `ship-subissue` |

> **Note**: After `review-pr`, if there are findings, use `review-fix-loop` before `ship-subissue`.

---

## Operations flow

This flow covers release, deployment, and monitoring activities. It is a continuous flow rather than one with defined start and end points.

### Flowchart

```mermaid
flowchart LR
    A[release-management] --> B[deployment]
    B --> C[observability]
    C -->|monitor and alert| C
    C -->|change needed| A
```

### Flow steps

| Step | Skill | Purpose | When to use it | What it produces |
|---|---|---|---|---|
| 1 | `release-management` | Plan the release train and CI handoff | Before each release | Release plan, deployment gates |
| 2 | `deployment` | Define how the project is built, released, and rolled back | During setup or infrastructure changes | Operational deployment seam |
| 3 | `observability` | Instrument and monitor production, then evaluate alerts | During design and continuously in production | SLIs, SLOs, dashboards, alert rules, incident signals |

> **Note**: This flow is cyclical. Production monitoring detects when a change should return through `release-management` and `deployment`.

---

## Work-items governance preflight

Before any work-item flow or review, `work-item-router` acts as the governance preflight.

### What is `work-item-router`?

`work-item-router` forces reading the governance index before routing specs, tickets, project boards, or publication flows.

### Purpose

- Verify that the issue tracker and ownership have been configured correctly
- Read the governance index (`../reference/agents/index.md`) before any work-item flow
- Ensure that triage labels, work-item format, and tracker configuration are up to date

### When to use it

- Before any work-item flow (`to-spec`, `to-tickets`, `review-pr`, etc.)
- When tracker governance or ownership may have changed
- At the start of a new work session

### What it produces

- Confirmed reading of the governance index
- Tracker configuration validation
- Fresh context for the next skill

### What comes next

For software-changing work, `engineering-preflight` runs before `ask-to` or any flow-specific implementation, ticketing, or publication skill. After preflight, use `ask-to` when routing is ambiguous or continue directly to the appropriate next skill.

---

## Routing and clarification

### `ask-to`

**Purpose**: Route to the next correct step when routing is ambiguous or the request is not a claimed work item.

**When to use it**:
- When the user asks "what do I do now?"
- When the request does not fit a known work-item flow
- After `work-item-router` when the next step is not clear

**What it produces**: Routing decision to the appropriate skill.

**What comes next**: The routed skill (typically `grill-with-docs` for feature work).

### `grill-with-docs`

**Purpose**: Sharpen plans through interview and update durable documentation when a codebase exists.

**When to use it**:
- When work is ambiguous and needs clarification
- When a codebase exists and durable docs must be updated
- Before creating a spec or plan

**What it produces**:
- Updated documentation (ADRs, domain docs)
- Sharpened plan with explicit decisions
- Preserved context for the next step

**What comes next**: `to-spec` to convert the sharpened plan into a published specification.

> **Note**: `grill-with-docs` is the codebase-oriented version of `grill`. Use `grill` when there is no existing codebase or when a lighter approach is desired.

---

## Specification and tickets

### `to-spec`

**Purpose**: Convert the current conversation into a specification published in the issue tracker.

**When to use it**:
- After `grill-with-docs` when the plan is sharpened
- When a durable specification is needed before splitting the work

**What it produces**: Specification published in the issue tracker with:
- Context and objective
- Explicit scope (in and out)
- Acceptance criteria
- Handoff traces for the next consumer

**What comes next**: `to-tickets` to split the specification into traceable tickets.

### `to-tickets`

**Purpose**: Split a plan, spec, or conversation into a set of tracer-bullet tickets, each declaring its blocking edges.

**When to use it**:
- After `to-spec` when a specification exists
- When work needs to be split into claimable slices

**What it produces**: Tracer-bullet tickets with:
- Narrow and end-to-end scope
- Explicit dependencies
- "Done" criteria
- Blocked/unblocked states

**What comes next**: `implement` to implement each ticket individually.

---

## Implementation

### `implement`

**Purpose**: Implement work from a spec or set of tickets.

**When to use it**:
- When a clear plan exists (spec or tickets)
- For each individual ticket in the flow

**What it produces**:
- Implemented code
- Associated tests
- Local validation and a real local commit SHA

**Boundary**: mutates only the local repository. It must not push, open or merge a PR, close an issue, or change remote tracker state.

**What comes next**: `publish-open-pr`, consuming the validated branch, commit SHA, scope, and gate evidence.

### `publish-open-pr`

**Purpose**: Publish a pull request from an already-prepared issue branch.

**When to use it**:
- After `implement` when work is ready for review
- When an issue branch is clean

**What it produces**: Opened pull request with:
- Change description
- Validation evidence
- References to linked issues/tickets

**Boundary**: owns the initial branch push and PR creation. It must not create or amend commits, fix findings, merge the PR, or close the issue.

**What comes next**: `review-pr` to review the PR.

---

## Review and repair

### `review-pr`

**Purpose**: Review changes since a fixed point against two separate axes: Standards and Spec.

**When to use it**:
- Always after `publish-open-pr`
- After `implement-review-fixes` in the repair cycle

**What it produces**: Review findings classified as:
- **Standards**: Code conventions, style, security, performance
- **Spec**: Compliance with specification, acceptance criteria

**Boundary**: reads and evaluates the fixed-point diff. It may publish a review result on a PR, but it does not edit files, create commits, push branches, merge PRs, or close issues.

**What comes next**:
- If there are findings → `review-fix-loop`
- If clean → `ship-subissue`

### `plan-review-fixes`

**Purpose**: Convert `review-pr` findings into a concrete remediation plan and publish it as a PR comment.

**When to use it**:
- When `review-pr` finds findings
- Within the `review-fix-loop` cycle

**What it produces**: Correction plan published as PR comment with:
- Findings list
- Planned corrections
- Estimated effort

**What comes next**: `implement-review-fixes` to execute the plan.

### `implement-review-fixes`

**Purpose**: Apply the corrections planned by `plan-review-fixes`.

**When to use it**:
- After `plan-review-fixes`
- Within the `review-fix-loop` cycle

**What it produces**: Code corrected according to the plan.

**Boundary**: applies only the supplied plan through the implementation handoff. It does not independently publish or merge the PR; the repair loop may push the resulting revision for the existing PR after validation.

**What comes next**: `review-pr` to re-review the same fixed point and revision fence.

### `review-fix-loop`

**Purpose**: Orchestrate the PR repair cycle until it is clean or blocked.

**When to use it**:
- When `review-pr` finds findings
- Coordinates `plan-review-fixes` and `implement-review-fixes`

**What it produces**: Plan-repair-execution-review cycle until:
- Clean PR → `ship-subissue`
- Unresolvable blocker → stop with evidence

**Cycle diagram**:

```mermaid
flowchart LR
    A[review-pr] -->|findings| B[plan-review-fixes]
    B --> C[implement-review-fixes]
    C --> A
    A -->|clean| D[ship-subissue]
```

---

## Shipping

### `ship-subissue`

**Purpose**: Merge clean PR, mark as completed, and close the linked issue — with release discipline.

**When to use it**:
- Only after clean `review-pr`
- Only when validation is known and green

**What it produces**:
- PR merge
- Linked issue closure
- Project tracker update
- Release notes if applicable

**Boundary**: owns merge, project/issue completion, issue closure, and post-merge branch deletion only after each result is verified or reconciled. It does not implement code, create commits, push branches, or fix review findings.

**What comes next**: `release-management` only when a release candidate is intended; otherwise the work item is complete.

> **Important**: `ship-subissue` is the only skill that can merge and close issues. Review must not be skipped.

---

## Alternative entry points

In addition to the standard feature flow, there are alternative entry points for specific situations:

| Skill | When to use it | Purpose |
|---|---|---|
| `project-development` | The project shape or stack is unclear | Evaluate project shape, agent fit, and architectural starting point |
| `project-viability` | A structured assessment of health, architecture, and scalability is needed | Analyze codebase against `CONTEXT.md` and ADRs before committing more work |
| `wayfinder` | The effort is too large for one session | Plan large chunk of work as a map of decision tickets on the issue tracker |
| `triage` | External issues or PRs need classification | Move external issues and PRs through a state machine of triage roles |
| `diagnosing-bugs` | A failure needs a tight reproduction loop | Diagnosis loop for hard bugs and performance regressions |
| `nextjs` | Next.js app surface needs clearer seams | Shape Next.js projects around routes, server/client seams, data flow |
| `react` | React component structure needs clearer seams | Design React component structure and state seams |
| `postgres` | PostgreSQL schema needs clearer seams | Shape PostgreSQL schema and query decisions |
| `auth` | Auth boundary needs clearer seams | Design authentication/authorization as an explicit seam |
| `deployment` | Deployment needs clearer seams | Define how the project is built, released, and rolled back |
| `observability` | Monitoring needs clearer seams | Production monitoring with alerts and runbooks |

### Entry points diagram

For software changes, run `engineering-preflight` before this routing decision.

```mermaid
flowchart TD
    A[ask-to] --> B{What type of work?}
    B -->|Standard feature| C[grill-with-docs]
    B -->|New project| D[project-development]
    B -->|Viability| E[project-viability]
    B -->|Large effort| F[wayfinder]
    B -->|External issues/PRs| G[triage]
    B -->|Hard bug| H[diagnosing-bugs]
    B -->|Specific stack| I[nextjs/react/postgres/auth/deployment]
```

---

## Branch conflict resolution

### `resolving-merge-conflicts`

**Purpose**: Resolve blocked or conflicting branch state — in-progress merge/rebase conflicts, PR branch corrections, or other branch-state blockers that need deliberate resolution.

**When to use it**:
- When a PR branch is in conflict during review or repair
- When merge/rebase is blocked
- When conflicts need to be resolved before continuing review or shipping

**What it produces**:
- Resolved branch state
- Solved merge/rebase conflict
- Branch ready to continue with review or shipping

**What comes next**:
- Return to `review-pr` to continue review
- Then `review-fix-loop` if there are findings
- Finally `ship-subissue` when clean

### Branch state rule

> **Critical rule**: If a PR branch is in conflict while review or repair is in progress, branch state resolution belongs to `resolving-merge-conflicts` before review or shipping continues.

### Conflict flowchart

```mermaid
flowchart TD
    A[review-pr] --> B{Conflict?}
    B -->|yes| C[resolving-merge-conflicts]
    C --> A
    B -->|no| D{findings?}
    D -->|yes| E[review-fix-loop]
    E --> A
    D -->|no| F[ship-subissue]
```

---

## Quick reference table

| Flow | Input | Output |
|---|---|---|
| **Standard** | `engineering-preflight` → `ask-to` → `grill-with-docs` → `to-spec` → `to-tickets` → (`implement` or approved `parallel-issue-fleet`) → `publish-open-pr` → `review-pr` → `ship-subissue` | Feature merged and delivered |
| **Bug fix** | `engineering-preflight` → `ask-to` → `diagnosing-bugs` → `tdd` → `implement` → `publish-open-pr` → `review-pr` → `ship-subissue` | Bug fixed and delivered |
| **Operations** | `release-management` → `deployment` → `observability` (continuous monitoring; return to release/deployment when a change is needed) | System operational and monitored |
| **Repair** | `review-pr` → `plan-review-fixes` → `implement-review-fixes` → `review-pr` | Clean PR for shipping |
| **Conflict** | Any flow → `resolving-merge-conflicts` → continue flow | Branch resolved |

---

## Quality bar

A quirk artifact is acceptable when it answers:

| Question | Why it matters |
|---|---|
| What is the source of truth? | Prevents drift and duplication |
| What is in scope? | Keeps slices narrow and claimable |
| What is explicitly out of scope? | Surfaces risk early |
| Who or what consumes this artifact afterward? | Makes handoffs durable |
| What evidence proves it is done? | Enables clean review and shipping |
| What risk remains? | Preserves uncertainty for the next step |

If an artifact cannot answer these questions, improve the artifact before routing it downstream.

---

## Navigation

- [Back to documentation index](../../README.md)
- [quirk Method](../explanation/quirk-method.md)
- [Skills Map](../reference/agents/skills-map.md)
- [Agent Skills Index](../reference/agents/index.md)
- [Adoption Guide](adoption.md)
