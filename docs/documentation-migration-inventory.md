# Documentation Migration Inventory

- Status: Accepted
- Date: 2026-12-10
- Owner: Project maintainer
- Scope: Existing documentation migration to the Open Source information architecture
- Verification: `npm run docs:check` validates the inventory's links and manifest.

## Classification rules

- `rewrite`: useful content that must be expressed in the new structure;
- `keep`: already valid and aligned with the new policy;
- `remove`: external, historical, duplicated, or invalid content;
- `replace`: a new document is required before the current one is removed.

## Completed migration

| Current area | Classification | Target | State | Owner | Verification |
|---|---|---|---|---|---|
| `CONTEXT.md` | rewrite | `CONTEXT.md` | Complete | Project maintainer | `npm run docs:check` and review against product boundary |
| `README.md` | rewrite | `README.md` | Complete | Project maintainer | Link validation and contributor review |
| `docs/README.md` | rewrite | `docs/README.md` | Complete | Project maintainer | `npm run docs:check` |
| `docs/decisions/` | remove/rebuild | `docs/decisions/` | Complete | Project maintainer | Indexed accepted decisions and documentation gate |
| `docs/academic/` | remove | none | Complete | Project maintainer | No active tree or manifest entry |
| `docs/follow-ups/` | remove | none | Complete | Project maintainer | No active tree or manifest entry |
| `docs/sources/` | remove | none | Complete | Project maintainer | No active tree or manifest entry |
| `docs/_local-books/` | keep locally | none | Complete | Project maintainer | Nine books preserved outside Git |
| `docs/requirements/` | rewrite | `docs/requirements/` and `docs/reference/` | Complete | Project maintainer | Requirements and traceability checks |
| `docs/architecture/` | rewrite | `docs/architecture/` | Complete | Project maintainer | Architecture links and application tests |
| `docs/implementation/` | rewrite | `docs/implementation/` and `docs/reference/` | Complete | Project maintainer | Contract review and documentation gate |
| `docs/operations/` | rewrite | `docs/operations/` | Complete | Project maintainer | Operational checks and documentation gate |
| `docs/quality/` | rewrite | `docs/quality/` | Complete | Project maintainer | Quality evidence and repository tests |
| `docs/engineering/` | replace | `docs/engineering/` and foundation policies | Complete | Project maintainer | Documentation audit and gate |
| `docs/design/` | rewrite | `docs/design/` and `docs/architecture/` | Complete | Project maintainer | Diagram/link validation |
| `docs/explanation/` | rewrite | `docs/explanation/` | Complete | Project maintainer | Link validation and editorial review |

## Remaining scoped work

The foundation migration is complete. The following maintenance work remains
explicitly scoped and is not a claim that the migration is unfinished:

1. **Advisory vocabulary cleanup** — Project maintainer; classify or rename the
    61 advisory findings reported by `node scripts/check-docs.mjs inventory`;
    `npm run docs:check` passes because none of these findings is blocking.
    Rerun the documentation gate after cleanup. This work does not include
    rewriting domain requirements solely to silence a token finding.
2. **Community contribution files** — `CONTRIBUTING.md` now provides the
   DeepPharma-specific contributor foundation. Project maintainers own future
   updates; validate links and the manifest in the same change.
3. **Future document moves** — The owner of any proposed move must update
   inbound links, the manifest, and this inventory in one pull request; no
   move is currently scheduled.
