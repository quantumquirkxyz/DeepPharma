# Documentation Audit

**Audit date:** 2026-12-10
**Scope:** current `docs/` tree after the documentation purge
**Method:** deterministic inventory, relative-link review, manifest reconciliation,
and preservation check for the nine local-only books
**Status:** completed with known non-blocking policy findings

## 1. Executive result

The repository now treats the current engineering documentation as canonical.
Historical summaries and follow-up deliverables are not runtime inputs. Their
technical constraints remain in the current requirements, design, architecture,
ADR, quality, and specification documents. CU-06, its rules, acceptance
criteria, and scenario tests remain in the technical requirements tree.

The nine third-party books remain preserved, unconverted, under
`docs/_local-books/`. They are local reference material, are not project
documentation, and are not runtime inputs.

## 2. Current inventory

The complete inventory is generated in
[`../documentation-manifest.json`](../documentation-manifest.json).

| Format | Count |
|---|---:|
| Markdown | 140 |
| PDF books | local-only |
| PlantUML | 17 |
| SVG | 14 |
| JSON | 7 |
| HTML | 1 |
| MJS | 1 |
| **Tracked documentation files** | **180** |

The manifest is the level-0 map and must change in the same revision as any
document addition, removal, or rename.

## 3. Current areas

| Area | Canonical content |
|---|---|
| `requirements/` | Actors, requirements, rules, use cases, scenarios, and traceability |
| `analysis/` | Use-case review and VOPC analysis |
| `design/` | UML diagrams, prototypes, and realizations |
| `architecture/` | Local baseline, views, data, quality, and risks |
| `adr/` | Architectural decisions |
| `quality/` | Test plan, catalog, and evidence |
| `engineering/` | Governance, controls, and audits |
| `_local-books/` | Local-only third-party reference books |
| `spec/` | SDD constitution, specification, plan, and tasks |
| `operations/`, `security/`, `implementation/` | Operational and technical boundaries |

## 4. Purge reconciliation

- References to deleted `academic/`, `sources/`, and `follow-ups/` documents
  were removed or changed to an explicit historical note.
- CU-03 and CU-04 retain their scenario and state information; their deleted
  prototype SVGs are not presented as implementation evidence.
- The business-current diagram retains its provisional assumptions without
  pointing to the deleted process audit.
- The diagram validation note now names only current PlantUML/SVG inputs.
- Historical evidence rows remain clearly labelled as historical or not
  executed; they do not become claims of production or institutional assurance.
- Verification expectations remain represented by the technical evidence gates
  in `baseline-closure-checklist.md`.

## 5. Validation

The read-only validator was run with:

```text
node scripts/check-docs.mjs enforce
```

Relevant results:

| Check | Result |
|---|---|
| Relative Markdown links | PASS |
| Manifest missing/stale entries | PASS |
| Manifest file count | PASS (`180`) |
| Nine books preserved locally | PASS |
| Academic-scope findings | PASS (local-only books excluded from the active tree) |
| Missing directory indexes | Informational findings |
| Status vocabulary findings | Informational findings |

Missing-index, status-vocabulary, and vocabulary findings are inventory policy
findings, not broken references. The books remain intentionally local-only and
are excluded from the active documentation tree.

## 6. Maintenance rules

1. Register every current document in `documentation-manifest.json`.
2. Update requirements, analysis, design, architecture, quality, and evidence
   together when a requirement changes.
3. Keep editable `.puml` sources beside their generated `.svg` artifacts.
4. Do not convert, overwrite, or delete the nine preserved books.
5. Mark historical evidence as historical and retain execution boundaries.
6. Re-run the inventory validator after structural documentation changes.
