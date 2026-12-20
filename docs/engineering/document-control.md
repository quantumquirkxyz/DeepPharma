# Document Control

**Status:** Accepted
**Technical owner:** DeepPharma team
**Source authority:** [`docs/README.md`](../README.md) and the authority map below

## Allowed statuses

- `Draft`: content under development.
- `Proposed`: decision or artifact subject to review.
- `Accepted`: decision authorized for the MVP.
- `Deprecated`: content no longer recommended for new use.
- `Superseded`: content replaced by a newer document.
- `Rejected`: content explicitly declined and not authoritative.

## Rules

1. Every document declares its version, status, source, and scope.
2. A proposal is not presented as compliance.
3. A designed test is not presented as an executed test.
4. An organization-provided decision requires a source or external owner.
5. A superseded ADR must point to its successor ADR.
6. Requirement changes update affected use cases, traceability, architecture,
   and tests.
7. Preserved books in `docs/_local-books/` are reference material only;
   they are not runtime inputs or substitutes for current project sources.

## Authority map

| Artifact | Authority |
|---|---|
| Historical evaluation criteria minimums | Technical evidence gates in [`baseline-closure-checklist.md`](baseline-closure-checklist.md) |
| Requirements and use cases | `docs/requirements/` after approval |
| Technical decisions | `docs/decisions/` |
| Current context | `CONTEXT.md` |
| Tests and evidence | `docs/quality/` |
| SDD | `docs/spec/` |
| Refinement status | `docs/engineering/` |

## Review

The baseline review must verify that there are no contradictory documents,
dead references, falsely approved statuses, or results without evidence.
