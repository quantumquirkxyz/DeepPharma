# Functional requirements

**Version:** 0.1
**Status:** Baseline proposal
**Source:** use cases`CU-01`to`CU-19`,`SRC-01`,`SRC-04`,`SRC-05`

| ID | Requirement | Use case | Status |
|---|---|---|---|
|RF-01| The system must record historical sets of inventory with provenance, version, period, and status. |CU-01| Proposed |
|RF-02| The system must train and evaluate models using validated sets and registered configurations. |CU-02| Proposed |
|RF-03| The system must generate risk predictions using an approved model and record its traceability. |CU-03| Proposed |
|RF-04| The system must allow you to consult, filter and manage prioritized alerts within the authorized scope. |CU-04,CU-14,CU-15| Proposed |
|RF-05| The system must record and consult current inventory by medication and health center. |CU-05,CU-13| Proposed |
|RF-06| The project must execute a documented SUS assessment on the prototype. |CU-06| Academic |
|RF-07| The system must validate data sets against a versioned schema. |CU-07| Proposed |
|RF-08| The system must generate reproducible versions of preprocessed data. |CU-08| Proposed |
|RF-09| The system must synchronize inventory using adapters from authorized external sources. |CU-09| Proposed |
|RF-10| The system must produce model evaluation reports. |CU-10| Proposed |
|RF-11| The system must record the life cycle of approved models. |CU-11| Proposed |
|RF-12| The system must show available explanations of predictions with its model and version. |CU-12| Candidate |
|RF-13| The system must show the details and origin of an alert. |CU-14| Candidate |
|RF-14| The system must record recognition, escalation and resolution of alerts. |CU-15| Candidate |
|RF-15| The system must notify critical conditions through authorized channels. |CU-16| Proposed |
|RF-16| The system must generate inventory, risk and management reports. |CU-17| Candidate |
|RF-17| The system must manage users, roles and access scopes. |CU-18| Candidate |
|RF-18| The system must allow configuring versioned sources and integrations. |CU-19| Candidate |

## Criteria

- Each requirement must be kept atomic, verifiable and traceable.
- “Proposed” does not mean approved by stakeholders.
- Candidate requirements will be consolidated after reviewing duplications and scope of the MVP.
-`CU-06`It is an academic validation requirement, not necessarily a functionality of the MVP.
