# Traceability matrix

**Version:** 0.3
**Status:** Consolidated documentary traceability; architecture evidence is proposed, not execution evidence

## 1. Requirements traceability

| Need | Feature | Requirement | Use case | Scenario | Designed test/evidence |
|---|---|---|---|---|---|
| NEC-01 Anticipate shortages | CAR-01 Risk prediction | RF-03,RNF-03,RNF-12,RNF-14 | CU-03 | ESC-CU03-01..05 | CP-CU03-01; not executed |
| NEC-02 Know current inventory | CAR-02 Inventory management | RF-05,RNF-05 | CU-05,CU-13 | ESC-CU05-01 | CP-CU05-01; not executed |
| NEC-03 Use reliable historical data | CAR-03 Data quality | RF-01,RF-07,RF-08 | CU-01,CU-07,CU-08 | ESC-CU01-01,ESC-CU07-01 | CP-CU01-01,CP-CU07-01; not executed |
| NEC-04 Evaluate models | CAR-04 ML lifecycle | RF-02,RF-10,RF-11 | CU-02,CU-10,CU-11 | ESC-CU02-01,ESC-CU10-01 | CP-CU02-01,CP-CU10-01; not executed |
| NEC-05 Act on risks | CAR-05 Actionable alerts | RF-04,RF-12,RF-13,RF-14,RNF-12,RNF-14,RNF-15,RNF-18 | CU-04,CU-14,CU-15,CU-16 | ESC-CU04-01..06 | CP-CU04-01; designed/documentary evidence; execution pending |
| NEC-06 Validate usability | CAR-06 Product evaluation | RF-06,RNF-06 | CU-06 | ESC-CU06-01 | CP-CU06-01; not executed |
| NEC-07 Integrate sources | CAR-07 Interoperability | RF-09,RF-18,RNF-09 | CU-09,CU-19 | ESC-CU09-01 | CP-CU09-01; not executed |
| NEC-08 Protect information | CAR-08 Access and audit | RF-17,RNF-18,RNF-19 | CU-18 | ESC-CU18-01 | CP-CU18-01; designed/documentary evidence; execution pending |
| NEC-09 Explain results | CAR-09 Transparency | RF-12,RNF-12 | CU-04,CU-12 | ESC-CU04-03,ESC-CU12-01 | CP-CU12-01; not executed |
| NEC-10 Inform decisions | CAR-10 Reports | RF-16,RNF-17 | CU-17 | ESC-CU17-01 | CP-CU17-01; not executed |

## 2. F2/F3 realization

| Realizacion | Artefactos | Catalogo canonico |
|---|---|---|
| `ESC-CU04-01` consulta/priorizacion | F2 sequence/communication 01, F3 `process-cu04-01` | `ESC-CU04-01`; invokes subflow `ESC-CU04-03` detail and `ESC-CU04-04` review |
| `ESC-CU04-02` empty/explicit MEDIO | F2 sequence/communication 02, F3 `process-cu04-02` | `ESC-CU04-02`; does not redefine 03/04/05/06 |
| `ESC-CU03-01` scheduled run | F3 `process-cu03-01`, logical/deployment views | `ESC-CU03-01`; failure and publication policy evidence |

## 3. Architecture evidence additions

| Criterion | Architecture evidence | Evidence status |
|---|---|---|
| Layered and ports/adapters | `logical-view.puml`, `architecture-document.md` | Proposed |
| Source/model fallback policy | ADR-004, ADR-024, `process-cu03-01.puml`, QA-03 | Proposed |
| Alert transition audit | ADR-018, `process-cu04-01.puml`, `RevisionAlerta` model | Proposed/documentary evidence |
| MVP versus deferred deployment | ADR-005, `deployment-view.puml` | Proposed |
| Traceable publication precondition | `process-view.puml`, process details | Proposed |

## Rules

- Non-existent references block artifact approval.
- `Not executed` means test design exists without execution evidence; `designed`/`proposed`/`documentary evidence` must not be reported as execution.
- Architecture evidence does not convert this proposal into an approved baseline.
