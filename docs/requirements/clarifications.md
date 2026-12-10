# Record of pending clarifications

**Status:** Open; each point blocks only the decisions it indicates.

| ID | Question | Responsible | Decision required | Release impact | Probe/evidence | Status |
|---|---|---|---|---|---|---|
| CL-01 | What is the authorized source and institutional unit of inventory? | Institutional stakeholder | Source and unit register | Real data validation | Authorized source record | Open |
| CL-02 | How is observed shortage defined and what is its horizon? | Domain Manager | Outcome and horizon policy | ML model and metrics | Approved label/horizon | Open |
| CL-03 | Which centers can consult and modify each role? | Institutional security manager | Scope/RBAC matrix | Authorization by area | Negative cross-center tests | Open |
| CL-04 | What is the specific policy for retention and deletion of institutional data? | Data Manager/privacy | Retention schedule | Institutional database and deployment | DEC-003 review | Open |
| CL-05 | What authorized technical contract does SALMI expose? | Integration Manager | Versioned adapter contract | Real integration | Contract fixture | Open |
| CL-06 | What environment and capacity limits will be used to measure performance? | Technical manager | Benchmark environment | RNF and SLO | DEC-007 benchmark record | Open |
| CL-07 | What protocol and sample will be used for CU-06/SUS? | Product-validation owner | Approved SUS protocol | SUS validation evidence | DEC-007 protocol/evidence | Open |
| CL-08 | What input formats will be approved first: CSV/XLSX, JSON or other? | Technical/product owner | Import contract | Import contract | Format fixtures | Open |
| CL-09 | Is the period 2019–2023 confirmed data or a working hypothesis? | Institutional stakeholder | Period provenance | CU-01 and historical dataset | Source/provenance record | Open |
| CL-10 | What institutional dataset will replace the synthetic dataset and what validation will it have? | Data Manager/ML | Authorized dataset and validation | Institutional generalization | DEC-003 evidence package | Open |
| CL-11 | What numerical evaluation thresholds will be adopted when domain context exists? | Data Manager/ML | Metric threshold policy | Future quantitative policy | Evaluation protocol | Open |
| HIP-01 | Validate whether the illustrative `<10` day threshold should classify `CRITICO`. | Institutional/domain owner | Risk-level threshold | CU-03 release policy | Approved threshold table | Open; scenario parameter only |
| HIP-02 | Validate whether illustrative `10–20` days should classify `MEDIO` and `>20` `OK`. | Institutional/domain owner | Risk-level thresholds | CU-03 release policy | Approved threshold table | Open; scenario parameter only |
| CL-12 | Define volume, environment, percentile and evidence for 10-minute, 2-second and 5-minute objectives. | Technical manager | Measurement conditions | RNF-03,RNF-04,RNF-13 | Reproducible benchmark | Open |

## Ruler

As long as a clarification remains open, the project can use fixtures
synthetics and technical proposals, but cannot present the decision as
institutionally approved nor close the dependent requirement.
