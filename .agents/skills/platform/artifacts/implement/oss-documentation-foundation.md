# Implement Artifact: Open Source Documentation Foundation

- **Status:** Partial
- **Branch:** `docs/oss-documentation-foundation`
- **Commit:** `bede40d70de10d9740c5c501acb7690839bc3a5a`
- **Next consumer:** `documentation-migration-and-decision-rebuild`

## Implemented

- Rebuilt `CONTEXT.md` as the Open Source product and documentation authority.
- Replaced `docs/README.md` with a Diataxis-based navigation model.
- Added documentation policy, migration inventory, decision policy, and
  validation policy.
- Deleted the previous ADR corpus and created an empty `docs/decisions` surface.
- Moved local third-party books to `docs/_local-books/` and updated ignore rules.
- Updated the documentation manifest and validator.

## Validation

- `git diff --check`: pass.
- `node --check scripts/check-docs.mjs`: pass.
- `npm run docs:check`: pass.
- `npm test`: 860 passed, 3 failed.

The three failures are expected blockers for the next slice: semantic audit and
requirements traceability still reference the deleted ADR surface and historical
ADR identifiers. Full decision and requirements migration is not complete.

## Remaining risks

The implementation and remaining technical documents still reference the deleted
ADR corpus. This branch is intentionally partial until requirements,
architecture, and validation contracts are rebuilt against `docs/decisions/`.
