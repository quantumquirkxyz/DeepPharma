# Architectural Quality Scenarios

**Version:** 0.1
**Status:** Proposed scenarios; objectives pending approval and measurement
**Source:** non-functional requirements, `SRC-11`, `SRC-12`, `SRC-14`

| ID | Attribute | Stimulus source | Stimulus | Environment | Response | Measure |
|---|---|---|---|---|---|---|
| QA-01 | Performance | Administrator | Loads a standard dataset | Documented local environment | The system records and validates the dataset | Time measured against RNF-01 |
| QA-02 | Performance | Scheduler | Starts daily inference | Valid data and enabled model | Entities are processed and results recorded | Time measured against RNF-03 |
| QA-03 | Availability | External source | SALMI does not respond | Active synchronization | Last valid state is retained and the failure recorded | Zero silent loss |
| QA-04 | Security | User | Requests data outside their scope | Operational system | Access is denied without revealing data | 100% of unauthorized cases rejected |
| QA-05 | Auditability | Administrator | Changes a role or integration | Active configuration | Actor, date, and change are recorded | 100% of changes auditable |
| QA-06 | Reproducibility | ML engineer | Repeats an experiment | Same dataset and configuration | Produces a comparable result | Complete configuration and version |
| QA-07 | Modifiability | Team | Replaces the SALMI adapter | Stable domain code | The domain requires no changes | Approved contract tests |
| QA-08 | Integrity | Pharmacist | Records an invalid quantity | Active form | It is rejected without altering inventory | 100% of invalid inputs controlled |
| QA-09 | Traceability | Auditor | Queries an alert | Historical data available | Model, prediction, and source are identified | Fully verifiable chain |
| QA-10 | Usability | Pharmacist | Queries critical alerts | Prototype or MVP | Finds and understands the information | SUS evidence and defined tasks |
| QA-11 | Observability | Operator | An integration error occurs | Operational environment | The failure is correlated and diagnosed | `traceId`, log, and runbook |
| QA-12 | Security | Auditor | An out-of-scope access attempt occurs | Operational system | The operation is denied and audited | Correlated event with no leakage |

## Rules

- Each scenario must derive from one or more `RNF-*`.
- The measure must be executable or documentable.
- Objectives not yet measured must not be presented as achieved.
- Quality scenarios guide architecture and testing.
