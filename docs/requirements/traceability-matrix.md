# Traceability matrix

**Version:** 0.2
**Status:** Consolidated documentary traceability; evidence of partial execution
or pending
**Source:** academic matrix`SRC-04`and registered requirements

## 1. Requirements traceability

| Need | Feature | Requirement | Use case | Scenario | Designed test/evidence |
|---|---|---|---|---|---|
|NEC-01Anticipate shortages |CAR-01Risk prediction |RF-03,RNF-03|CU-03|ESC-CU03-01|CP-CU03-01; not executed |
|NEC-02Know current inventory |CAR-02Inventory management |RF-05,RNF-05|CU-05,CU-13|ESC-CU05-01|CP-CU05-01; partially executed |
|NEC-03Use reliable historical data |CAR-03Data quality |RF-01,RF-07,RF-08|CU-01,CU-07,CU-08|ESC-CU01-01,ESC-CU07-01|CP-CU01-01,CP-CU07-01; not executed |
|NEC-04Evaluate models |CAR-04ML lifecycle |RF-02,RF-10,RF-11|CU-02,CU-10,CU-11|ESC-CU02-01,ESC-CU10-01|CP-CU02-01,CP-CU10-01; not executed |
|NEC-05Act on risks |CAR-05Actionable Alerts |RF-04,RF-14,RF-15|CU-04,CU-14,CU-15,CU-16|ESC-CU04-01,ESC-CU15-01|CP-CU04-01,CP-CU15-01; partially executed |
|NEC-06Validate usability |CAR-06Product evaluation |RF-06,RNF-06|CU-06|ESC-CU06-01|CP-CU06-01; not executed |
|NEC-07Integrate sources |CAR-07Interoperability |RF-09,RF-18,RNF-09|CU-09,CU-19|ESC-CU09-01|CP-CU09-01; not executed |
|NEC-08Protect information |CAR-08Access and audit |RF-17,RNF-18,RNF-19|CU-18|ESC-CU18-01|CP-CU18-01; partially executed |
|NEC-09Explain results |CAR-09Transparency |RF-12,RNF-12|CU-12|ESC-CU12-01|CP-CU12-01; not executed |
|NEC-10Inform decisions |CAR-10Reports |RF-16,RNF-17|CU-17|ESC-CU17-01|CP-CU17-01; not executed |

## 2. Traceability rules

- Every approved requirement must relate to at least one use case, scenario, architectural decision or test.
- Every use case must have related requirements.
- Every approved scenario must have at least one test case.
- Every interaction message must be traceable to a responsibility.
- Non-existent references block artifact approval.
-`Not executed`indicates that a test design exists, but no evidence of
execution.
-`Partially executed`indicates evidence of the tracer bullet, not the
complete academic scenario.

## 3. Status

This matrix is ​​a first technical projection. It must be aligned with the official academic matrix when its final columns are extracted and after validating requirements with stakeholders.

## 4. Coverage of technical decisions and added criteria

Traceability criterion by criterionAC-01–AC-14remains in
`docs/requirements/acceptance-traceability-mvp.md`.

| Decision / criterion | Related artifact | Designed verification | Evidence |
|---|---|---|---|
| Dataset validated before applying |ADR-002,RF-01| valid load integration/invalid| Partial |
| Reproducible ML and auditable fallback |ADR-003,ADR-024,AC-06b| training, load failure and degradation | Pending |
| Cycle and human approval of models |ADR-009,ADR-029| state transition and non-automation | Pending |
| Temporal validation and ML metrics |ADR-016,ADR-017| temporal evaluation and reporting of metrics | Pending |
| Lineage of results |ADR-025,AC-06c| source, version, dataset and persistence`traceId`| Pending |
| Drift monitoring |ADR-026,AC-06d| fixture with controlled change | Pending |
| Alerts and notifications |ADR-018,ADR-019| transition table and mock adapter | Partial |
| RBAC, scope and audit |ADR-006,ADR-020,ADR-030,ADR-031| anonymous access, insufficient role and incorrect scope | Partial |
| Restricted data |ADR-021,ADR-032,ADR-033| separation, encryption and exceptional access | Pending |
| Recovery and rollback |ADR-014,ADR-034,ADR-035| restore, incident and kill switch | Pending |
| Performance and SUS |ADR-022,ADR-023| benchmark and academic protocol | Pending |

The academic matrix retains its references and does not convert these technical
criteria into executed results.
