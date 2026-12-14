# MVP Tracker Design

**Status:** Design closed and published in the MVP GitHub Project
**Date:** 2026-11-25

## Project

- **Owner:** `quantumquirkxyz`
- **Repository:** `quantumquirkxyz/DeepPharma`
- **Title:** `DeepPharma — MVP`
- **Visibility:** public
- **Views:** `Board Delivery`, `Delivery Table`, `Blocked and Triage`, and
  `Traceability`

## Milestones

1. `M0 — Baseline and governance`
2. `M1 — Data and inventory`
3. `M2 — ML risk and fallback`
4. `M3 — Alerts, audit, and notifications`
5. `M4 — Security, operations, and verification`

Each Milestone will have a Parent Spec.

## Hierarchy

```text
Milestone
└── Parent Spec (Issue type:spec)
    └── Sub-Spec (Issue type:sub-spec)
        └── Ticket
            └── Branch
                └── Pull Request
```

Parent Spec → Sub-Spec → Ticket relationships must use native sub-issues.
Execution dependencies are expressed separately through `blocked_by`.

## Canonical Labels

Each work item uses:

- one `status:*`;
- one `type:*`;
- `area:requirements`;
- one `priority:*`;
- one `risk:*`.

Priority and Risk are mandatory for publishable MVP work items; use
`risk:unknown` when risk has not yet been evaluated.

### Types

- Parent Spec: `type:spec`;
- Sub-Spec: `type:sub-spec`;
- Ticket: specific type;
- non-speculative documentation: `type:documentation`.

Native GitHub Issue Types are optional. If available, they must map exactly to
these labels; otherwise labels remain the only classification mechanism.

### Risk

`risk:critical`, `risk:high`, `risk:medium`, `risk:low`,
`risk:unknown`.

### Synchronization

Issues and PRs carry these labels. The Project mirrors the Labels and keeps
its native `Status` field aligned with `status:*`. Priority and Risk are not
duplicated as custom fields.

Status also includes `status:needs-info`; it is distinct from
`area:requirements`. `status:blocked` remains cross-cutting and
`status:out-of-scope` is terminal.

These tracker labels are an external workflow contract, not artifact lifecycle
values. When tracker state is serialized into a software-engineering artifact,
it must be mapped to the closest value in the closed artifact lifecycle
vocabulary.

Synchronization will be implemented through verifiable GitHub Actions
automation or UI rules; it will not be assumed that GraphQL creates it.

## Delivery Rules

- Tracker and PRs in English.
- Maximum one PR per Ticket.
- Branch: `issue/<number>-<slug>`.
- The PR copies the Ticket's labels and Milestone.
- `Closes #N` only when automatic closure is intentional.
- Open PR: Ticket and PR in `status:review`; verified merge: both in
  `status:done`; closure without a merge does not complete the Ticket.
- Do not create anything remotely until the baseline is approved and the
  corresponding publication workflow is executed.
