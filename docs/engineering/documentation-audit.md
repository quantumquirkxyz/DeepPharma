# Documentation Audit

**Audit date:** 2026-12-10
**Scope:** current `docs/` tree after the documentation purge
**Method:** deterministic inventory, relative-link review, manifest reconciliation,
and preservation check for the six local-only books
**Status:** completed with known non-blocking policy findings

## 1. Executive result

The repository now treats the current engineering documentation as canonical.
Historical summaries and follow-up deliverables are not runtime inputs. Their
technical constraints remain in the current requirements, design, architecture,
decisions, quality, and specification documents. CU-06, its rules, acceptance
criteria, and scenario tests remain in the technical requirements tree.

The six third-party books remain preserved, unconverted, under
`docs/_local-books/`. They are local reference material, are not project
documentation, and are not runtime inputs.

## 2. Current inventory

The complete inventory is generated in
[`../documentation-manifest.json`](../documentation-manifest.json).

| Format                          |      Count |
| ------------------------------- | ---------: |
| Markdown                        |        104 |
| PDF books                       | local-only |
| PlantUML                        |         17 |
| SVG                             |         14 |
| JSON                            |          3 |
| HTML                            |          1 |
| MJS                             |          1 |
| **Tracked documentation files** |    **140** |

The manifest is the level-0 map and must change in the same revision as any
document addition, removal, or rename.

## 3. Current areas

| Area                                          | Canonical content                                                   |
| --------------------------------------------- | ------------------------------------------------------------------- |
| `requirements/`                               | Actors, requirements, rules, use cases, scenarios, and traceability |
| `analysis/`                                   | Use-case review and VOPC analysis                                   |
| `design/`                                     | UML diagrams, prototypes, and realizations                          |
| `architecture/`                               | Local baseline, views, data, quality, and risks                     |
| `decisions/`                                  | Architectural decisions                                             |
| `quality/`                                    | Test plan, catalog, and evidence                                    |
| `engineering/`                                | Governance, controls, and audits                                    |
| `_local-books/`                               | Local-only third-party reference books                              |
| `spec/`                                       | SDD constitution, specification, plan, and tasks                    |
| `operations/`, `security/`, `implementation/` | Operational and technical boundaries                                |

## 4. Purge reconciliation

- References to deleted `external/`, `sources/`, and `follow-ups/` documents
  were removed or changed to an explicit historical note.
- CU-03 and CU-04 retain their scenario and state information; their deleted
  prototype SVGs are not presented as implementation evidence.
- The business-current diagram retains its provisional assumptions without
  pointing to the deleted process audit.
- The diagram validation note now names only current PlantUML/SVG inputs.
- Historical evidence rows remain clearly labelled as historical or not
  executed; they do not become claims of production or external assurance.
- Verification expectations remain represented by the technical evidence gates
  in `baseline-closure-checklist.md`.

## 5. Validation

The read-only validator was run with:

```text
node scripts/check-docs.mjs enforce
```

Relevant results:

| Check                          | Result                      |
| ------------------------------ | --------------------------- |
| Relative Markdown links        | PASS                        |
| Manifest missing/stale entries | PASS                        |
| Manifest file count            | PASS (`140`)                |
| Six books preserved locally    | PASS                        |
| Blocking documentation gate    | PASS (no blocking findings) |

The validator currently reports 59 advisory findings: 54 intentional
institutional-scope findings and 5 status-vocabulary findings. The institutional
terms describe explicit synthetic-data, external-system, and non-production
boundaries; the status terms are external tracker labels. These are retained as
accepted false positives rather than hidden or presented as successful validation.
They do not block the documentation gate. The books remain intentionally
local-only and are excluded from the active documentation tree.

## 6. Maintenance rules

1. Register every current document in `documentation-manifest.json`.
2. Update requirements, analysis, design, architecture, quality, and evidence
   together when a requirement changes.
3. Keep editable `.puml` sources beside their generated `.svg` artifacts.
4. Do not convert, overwrite, or delete the six preserved books.
5. Mark historical evidence as historical and retain execution boundaries.
6. Re-run the inventory validator after structural documentation changes.
