# Refinement Reconciliation — 2026-11-26

**Status:** `blocked` with a manual exception approved by `ADR-060`

The independent review invalidated the first artifact version because of
incomplete traceability, contradictory statuses, and unverifiable digests. The
current version incorporates every AC-01–AC-14 criterion, owners, statuses,
oracles, risks, and fixed-point hashes.

## Decision

- Historical `*-approved.json` artifacts remain `superseded`.
- `*-final.json` artifacts are the only current candidate version.
- No Project, Milestone, Issue, Sub-Spec, Ticket, branch, or PR is created.
- `refined-awaiting-review` is not emitted.
- The manual exception in `ADR-060` permits hierarchical planning and
  publication, but does not make automatic refinement successful.

## Required work

1. Reconcile the spec with `requirements-review.md`.
2. Complete requirements, criteria, tests, and bidirectional traceability
   (the AC-01–AC-14 matrix is already consolidated; executable evidence remains
   incomplete).
3. Obtain formal approval of requirements and architecture.
4. Generate new artifacts with a fixed point and verifiable digests.
5. Re-run critic, verifier, and `automatic-refinement`.
