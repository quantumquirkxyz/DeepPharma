# Non-functional requirements

**Version:** 0.1
**Status:** Baseline proposal
**Source:** `SRC-01`, `SRC-03`, `SRC-11`, `SRC-14`, `SRC-15`

| ID | Category | Verifiable requirement | Status |
|---|---|---|---|
|RNF-01| Performance | Record a standard set of up to 50,000 records in less than 5 minutes, when capacity is approved and measured. | Proposed |
|RNF-02| ML Performance | Complete training within the approved limit for the documented environment. | Slope measurement |
|RNF-03| ML Performance | Measure prediction-run completion under a documented environment, volume and percentile. | Evaluation objective; target pending |
|RNF-04| UI Performance | Measure dashboard loading under a documented environment, volume and percentile. | Evaluation objective; target pending |
|RNF-05| Performance | Reflect an inventory update within the approved target time. | Slope measurement |
|RNF-06| Usability | Obtain and document the SUS evaluation under the approved protocol. | Validation activity |
|RNF-07| Reproducibility | Repeat a validation with the same version and configuration producing an explainable result. | Proposed |
|RNF-08| ML Reproducibility | Repeat processing and training with dataset, configuration and registered seeds. | Proposed |
|RNF-09| Integration | Log timeout, error and recovery from external sources without silent loss of valid data. | Proposed |
|RNF-10| ML Evaluation | Maintain metrics, dataset, version, configuration and limitations of each evaluation. | Proposed |
|RNF-11| Auditability | Maintain model approval, promotion and retirement decisions. | Proposed |
|RNF-12| Transparency | Identify model or deterministic fallback, version, date and limitations of a displayed prediction. | Candidate |
|RNF-13| Consultation | Apply a measured response objective for inventory queries. | Evaluation objective; target pending |
|RNF-14| Traceability | Relate alerts to predictions, models or fallback, data and dates. | Proposed |
|RNF-15| Audit | Register actor, date, previous and new alert state in alert actions. | Proposed |
|RNF-16| Notifications | MVP: record simulated attempt, outcome, retry context and intended recipient; organization-provided delivery is outside MVP. Any timing target remains pending measurement. | Evaluation objective; target pending |
|RNF-17| Reports | Generate reports within the target time defined for each volume. | Slope measurement |
|RNF-18| Security | Apply authentication, RBAC authorization, least privilege, and access change auditing. | Proposed |
|RNF-19| Security | Do not expose secrets, credentials or unauthorized data in code, logs or reports. | Proposed |
|RNF-20| Maintainability | Maintain separation between domain, adapters, persistence and interfaces through versioned contracts. | Proposed |
|RNF-21| Availability | Report degradation or unavailability from external sources without presenting outdated data as current. | Proposed |
|RNF-22| Accessibility | Apply approved accessibility criteria to the dashboard and evaluated prototypes. | Candidate |

Definitive performance values ​​require documented measurement, hardware, volume, and test conditions.
