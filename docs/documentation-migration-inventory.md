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

## Initial classification

| Current area | Classification | Target | Notes |
|---|---|---|---|
| `CONTEXT.md` | rewrite | `CONTEXT.md` | Rebuilt as the product authority. |
| `README.md` | rewrite | `README.md` | Open Source entry point. |
| `docs/README.md` | rewrite | `docs/README.md` | Diataxis navigation. |
| `docs/decisions/` | remove | `docs/decisions/` | Existing decisions are deleted and rebuilt from zero. |
| `docs/academic/` | remove | none | Legacy source authority and deliverables removed. |
| `docs/follow-ups/` | remove | none | Historical legacy deliverables removed. |
| `docs/sources/` | remove | none | External source authority removed. |
| `docs/_local-books/` | keep locally | none | Third-party books remain outside Git. |
| `docs/requirements/` | rewrite | `docs/reference/` | Retain only current product requirements and contracts. |
| `docs/architecture/` | rewrite | `docs/architecture/` | Rebuild around the current design. |
| `docs/implementation/` | rewrite | `docs/reference/` | Convert contracts into reference documentation. |
| `docs/operations/` | rewrite | `docs/operations/` | Retain verified operational procedures. |
| `docs/quality/` | rewrite | `docs/quality/` | Retain executable verification and release evidence. |
| `docs/engineering/` | replace | `docs/documentation-policy.md` | Replace legacy governance with Open Source policy. |
| `docs/design/` | rewrite | `docs/architecture/` | Keep only current design material. |
| `docs/explanation/` | rewrite | `docs/explanation/` | Convert useful concepts into explanatory documentation. |

## Next migration slices

1. Rebuild the decision set under `docs/decisions/`.
2. Classify and rewrite requirements into `docs/reference/`.
3. Rebuild architecture documentation and current diagrams.
4. Rebuild operations and quality documentation.
5. Add community files and contributor workflows.
6. Remove superseded documents after replacement validation.
