# Documentation Migration Inventory

- Status: In progress
- Date: 2026-12-15
- Owner: Project maintainer
- Scope: Reduce active documentation to the DeepPharma product core
- Verification: `npm run docs:check`, link validation, manifest consistency, and contributor review

## Target tree

The active product documentation contains only:

- `README.md`
- `CONTEXT.md`
- `docs/README.md`
- `docs/decisions/`
- `docs/reference/`
- `docs/operations/`
- `docs/quality/`
- `docs/documentation-policy.md`
- this inventory

Tooling documentation is not part of the DeepPharma product documentation
surface. The tooling itself remains outside this tree.

## Classification rules

- **retain**: current contributor-facing product content with a clear owner and consumer;
- **merge**: current content moved into one canonical document;
- **rewrite**: current content whose boundary or language is wrong;
- **remove**: historical, research-style, duplicate, tooling-specific, vague, or unconsumed content.

## Migration map

| Area | Action | Destination | State |
|---|---|---|---|
| `CONTEXT.md` | rewrite | `CONTEXT.md` | complete |
| `README.md` | rewrite | `README.md` | complete |
| `docs/README.md` | rewrite | `docs/README.md` | complete |
| `docs/documentation-policy.md` | rewrite | same file | complete |
| `docs/decisions/` | consolidate | same directory | pending |
| `docs/reference/api/` | retain and compact | same directory | pending |
| `docs/reference/agents/` | remove | none | pending |
| `docs/reference/software-engineering/` | remove | none | pending |
| `docs/reference/adr/` | remove | `docs/decisions/README.md` | pending |
| `docs/architecture/` | merge/remove | `CONTEXT.md` and `docs/reference/` | pending |
| `docs/requirements/` | merge/remove | `docs/reference/` and `docs/quality/` | pending |
| `docs/implementation/` | merge/remove | `docs/reference/` | pending |
| `docs/security/` | merge/remove | `docs/decisions/` and `docs/operations/` | pending |
| `docs/operations/` | retain and compact | same directory | pending |
| `docs/quality/` | retain and consolidate | same directory | pending |
| `docs/engineering/` | remove/merge | `docs/quality/` only where current | pending |
| `docs/design/` | remove | none | pending |
| `docs/analysis/` | remove | none | pending |
| `docs/explanation/` | remove | none | pending |
| `docs/spec/` | remove | `CONTEXT.md`, decisions, or reference where verified | pending |
| `docs/how-to/` | remove tooling docs; merge product procedures | `README.md` or `docs/operations/` | pending |
| `docs/guides/` | remove | `README.md` or `docs/operations/` | pending |
| `docs/tutorials/` | remove unless a live contributor path requires it | `README.md` | pending |
| `docs/glossary.md` | merge | `CONTEXT.md` | pending |

## Required checks before removal

1. Search inbound links and script references.
2. Copy only current, verified contract or procedure content.
3. Update `docs/README.md`, `README.md`, and this inventory together.
4. Regenerate `documentation-manifest.json`.
5. Run `npm run docs:check`.
6. Review the final tree as a contributor.

## Explicit non-goals

- Do not move tooling documentation into a public archive.
- Do not preserve duplicate requirements or historical release narratives.
- Do not turn operational signals into clinical claims.
- Do not delete `.agents/skills/` or runtime tooling outside `docs/`.
