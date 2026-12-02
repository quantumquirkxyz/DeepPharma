# Non-functional requirements

**Version:** 0.1
**Status:** Baseline proposal
**Fountain:**`SRC-01`,`SRC-03`,`SRC-11`,`SRC-14`,`SRC-15`

| ID | Category | Verifiable requirement | Status |
|---|---|---|---|
|RNF-01| Performance | Record a standard set of up to 50,000 records in less than 5 minutes, when capacity is approved and measured. | Proposed |
|RNF-02| ML Performance | Complete training within the approved limit for the documented environment. | Slope measurement |
|RNF-03| ML Performance | Complete a prediction run within the approved target time. | Slope measurement |
|RNF-04| UI Performance | Load the dashboard within the approved target time under a defined load. | Slope measurement |
|RNF-05| Performance | Reflect an inventory update within the approved target time. | Slope measurement |
|RNF-06| Usability | Obtain and document the SUS evaluation under the approved protocol. | Academic |
|RNF-07| Reproducibility | Repeat a validation with the same version and configuration producing an explainable result. | Proposed |
|RNF-08| ML Reproducibility | Repeat processing and training with dataset, configuration and registered seeds. | Proposed |
|RNF-09| Integration | Log timeout, error and recovery from external sources without silent loss of valid data. | Proposed |
|RNF-10| ML Evaluation | Maintain metrics, dataset, version, configuration and limitations of each evaluation. | Proposed |
|RNF-11| Auditability | Maintain model approval, promotion and retirement decisions. | Proposed |
|RNF-12| Transparency | Identify model, version, date and limitations of a displayed prediction. | Candidate |
|RNF-13| Consultation | Apply a measured response objective for inventory queries. | Slope measurement |
|RNF-14| Traceability | Relate alerts to predictions, models, data and dates. | Proposed |
|RNF-15| Audit | Register actor, date, previous and new status in alert actions. | Proposed |
|RNF-16| Notifications | Record delivery, failure, retry and recipient within the approved target time. | Slope measurement |
|RNF-17| Reports | Generate reports within the target time defined for each volume. | Slope measurement |
|RNF-18| Security | Apply authentication, RBAC authorization, least privilege, and access change auditing. | Proposed |
|RNF-19| Security | Do not expose secrets, credentials or unauthorized data in code, logs or reports. | Proposed |
|RNF-20| Maintainability | Maintain separation between domain, adapters, persistence and interfaces through versioned contracts. | Proposed |
|RNF-21| Availability | Report degradation or unavailability from external sources without presenting outdated data as current. | Proposed |
|RNF-22| Accessibility | Apply approved accessibility criteria to the dashboard and evaluated prototypes. | Candidate |

Definitive performance values ​​require documented measurement, hardware, volume, and test conditions.
