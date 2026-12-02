# Architectural Risk Register

**Version:** 0.1
**Status:** Initial register; risks remain open until evidence

| ID | Risk | Probability | Impact | Mitigation | Closure evidence |
|---|---|---:|---:|---|---|
| RSK-01 | SALMI contract is unavailable | High | High | Simulated adapter and stable port | Authorized contract or documented simulation |
| RSK-02 | Historical data is insufficient or unauthorized | Medium | High | Public/synthetic dataset, provenance, and validation | Source and quality record |
| RSK-03 | Predictive model does not achieve useful performance | Medium | High | Baseline model, metrics, and explicit limits | Reproducible report |
| RSK-04 | Monolith becomes highly coupled | Medium | Medium | Modules, contracts, dependency review | Architecture review |
| RSK-05 | Documentation, diagrams, and code diverge | High | High | Traceability and quality gates | Updated matrix and review |
| RSK-06 | Sensitive data is exposed | Low | High | Authorized data, RBAC, and secret review | Scan and permission evidence |
| RSK-07 | Training competes with the API | Medium | Medium | Separate worker and operational limit | Load test |
| RSK-08 | Academic requirements and the MVP conflict | Medium | High | Separate mandatory and supplementary work | Rubric audit |

## Statuses

- `open`
- `mitigated`
- `accepted`
- `closed`

All risks begin in `open` status until evidence is presented.
