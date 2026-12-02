# ADR-053 — Tracker Publication Order

**Status:** Accepted for preparation; remote mutations pending
**Date:** 2026-11-25
**Decision-maker:** Project owner

## Decision

After the baseline is approved:

1. `make-project` creates and configures `DeepPharma — MVP`;
2. the five Milestones are created;
3. `to-spec` publishes one Parent Spec per Milestone;
4. the Sub-Specs are published as native sub-issues;
5. `to-tickets` publishes the Tickets as Sub-Spec sub-issues;
6. `implement` works only on Tickets with `status:ready`.

Each operation retains its own approval, checkpoint, and evidence.

## Consequences

- The Project exists before the work hierarchy is populated.
- A partial failure does not authorise repeating mutations blindly.
- Publication remains separate from implementation and PRs.
