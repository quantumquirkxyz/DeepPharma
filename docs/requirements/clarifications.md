# Record of pending clarifications

**Status:** Open; each point blocks only the decisions it indicates.

| ID | Question | Responsible | Blocks | Status |
|---|---|---|---|---|
| CL-01 | What is the authorized source and institutional unit of inventory? | Institutional stakeholder | Real data validation | Open |
| CL-02 | How is observed shortage defined and what is its horizon? | Domain Manager | ML model and metrics | Open |
| CL-03 | Which centers can consult and modify each role? | Institutional security manager | Authorization by area | Open |
| CL-04 | What is the specific policy for the retention and deletion of institutional data? | Data Manager/privacidad| Institutional database and deployment | Open; minimum controls defined inADR-021and provisional retention inADR-008|
| CL-05 | What authorized technical contract does SALMI expose? | Integration Manager | Real integration | Open |
| CL-06 | What environment and capacity limits will be used to measure performance? | Technical manager | RNF and SLO | Open; measurement strategy defined inADR-022|
| CL-07 | What protocol and sample will be used toCU-06/SUS? | Academic manager | SUS academic evidence | Open; separation and minimum requirements defined inADR-023|
| CL-08 | What input formats will be approved first: CSV/XLSX, JSON or other? | Technical/academic manager | Import contract | Open |
| CL-09 | Is the period 2019–2023 confirmed data or just a working hypothesis? | Institutional stakeholder |CU-01and historical dataset | Open |
| CL-10 | What institutional dataset, if any, will subsequently replace the synthetic dataset and what validation will it have? | Data Manager/ML| Institutional generalization | Open |
| CL-11 | What minimum numerical evaluation thresholds will be adopted when domain context exists? | Data Manager/ML| Future quantitative policy; the approval process is already defined | Open |
| HIP-01 | Validate whether the illustrative `<10` day threshold should classify `CRITICO`. | Institutional/domain owner | CU-03 risk level | Open; scenario parameter only |
| HIP-02 | Validate whether the illustrative `10–20` day threshold should classify `MEDIO` and `>20` `OK`. | Institutional/domain owner | CU-03 risk level | Open; scenario parameter only |
| CL-12 | Define volume, environment, percentile and evidence for 10-minute, 2-second and 5-minute evaluation objectives. | Technical manager | RNF-03,RNF-04,RNF-13 | Open |

## Ruler

As long as a clarification remains open, the project can use fixtures
synthetics and technical proposals, but cannot present the decision as
institutionally approved nor close the dependent requirement.
