# Documentation Migration Inventory

- Status: Reconciled
- Date: 2026-12-15
- Owner: Project maintainer
- Scope: Reduce active documentation to the DeepPharma product core
- Verification: `npm run docs:check`, link validation, manifest consistency, and contributor review

## Target tree

The contributor-facing index prioritizes the product core:

- `README.md` and `CONTEXT.md`;
- `docs/decisions/`, `docs/reference/`, `docs/operations/`, and `docs/quality/`;
- the canonical requirements, architecture, specification, and how-to documents
  retained below because repository tests, skills, and contributor references
  consume them;
- `docs/documentation-policy.md` and this inventory.

Tooling documentation remains outside `docs/`; retained compatibility references
are not evidence of product capability.

## Classification rules

- **retain**: current contributor-facing product content with a clear owner and consumer;
- **merge**: current content moved into one canonical document;
- **rewrite**: current content whose boundary or language is wrong;
- **remove**: historical, research-style, duplicate, tooling-specific, vague, or unconsumed content.

## Migration map

The previous compaction proposal removed canonical files still consumed by the
repository. Those files are restored and indexed; no deletion is pending in this
inventory. Future consolidation must first update every inbound link, test, and
skill reference in the same change.

| Area | Action | Destination | State |
|---|---|---|---|
| `CONTEXT.md`, `README.md`, `docs/README.md` | retain and reconcile | same files | complete |
| `docs/decisions/`, `docs/reference/`, `docs/operations/`, `docs/quality/` | retain | same directories | complete |
| `docs/architecture/` and `docs/requirements/` | restore and retain | same directories | complete |
| `docs/how-to/`, `docs/spec/`, `docs/implementation/`, `docs/security/` | restore and retain | same directories | complete |
| `docs/reference/agents/` and `docs/reference/software-engineering/` | restore and retain | same directories | complete |
| `docs/analysis/`, `docs/design/`, `docs/engineering/`, `docs/explanation/`, `docs/guides/`, `docs/tutorials/` | restore and index | same directories | complete |
| `docs/documentation-manifest.json` | regenerate | same file | complete |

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
