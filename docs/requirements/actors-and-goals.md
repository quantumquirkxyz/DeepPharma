# Catalog of actors and objectives

**Status:** Canonical draft for Seguimiento 1; pending institutional validation
**Version:** 0.1
**Source:** DeepPharma academic baseline and confirmed team decisions
**Last update:** 2026-11-25

## 1. Purpose

This catalog identifies the external actors that interact with DeepPharma, their objectives and their limits of responsibility. It is the prior source to the general use case model.

DeepPharma includes inventory ingestion and validation, training and operational use of predictive models, risk and alert generation, dashboard consultation, and inventory updating. It does not include SALMI's internal operation, the administrative purchasing decision, the physical delivery of medications or clinical patient care.

## 2. Human actors

| ID | Actor | Main objective | Responsibilities |
| --- | --- | --- | --- |
|ACT-01| System Administrator | Maintain DeepPharma technical configuration and operation | Users, configuration, integrations and authorized manual runs |
|ACT-02| Pharmacist | Anticipate and respond to shortage risk | Update inventory, consult alerts, register review and act according to procedures |
|ACT-03| Machine Learning Engineer | Train, evaluate and record predictive models | Prepare data, run training and evaluate models |
|ACT-04| Usability evaluator | Evaluate the usability of the product | Coordinate and analyze the SUS evaluation as an external activity |
|ACT-05| Pharmacy Manager | Manage inventory operation and pharmacy alerts | Monitor inventory, alerts and reports in the assigned area |

`ACT-01` and `ACT-05` are independent actors. Generalization is not established until there is evidence that one inherits the capabilities of the other.

The main value actor is `ACT-02` Pharmacist.

## 3. External systems

| ID | Actor | Interaction | Status |
| --- | --- | --- | --- |
|EXT-01| SALMI / authorized external source | Potential inventory sync source or destination | Target integration; pending technical contract |
|EXT-02| Public data portal | Provides authorized historical data for `CU-01` | Target source; API or stable format pending verification |
|EXT-03| Notification service | Receives authorized critical-risk notification requests | Target integration; delivery contract pending |

SALMI's lack of technical contract is a risk and a restriction. The first MVP will not assume direct access to SALMI; You may use authorized synthetic or public data and adapters.

The data from the Open Data Portal must record origin, version, download date and quality controls. Public, synthetic and institutional data will be distinguished.

## 4. High-level use cases

| ID | Use case | Initiating actor | Objective |
| --- | --- | --- | --- |
|CU-01| Record historical inventory data |ACT-01| Load, validate and prepare historical data |
|CU-02| Train and evaluate ML models |ACT-03| Compare and register an approved model |
|CU-03| Generate risk predictions |ACT-01 in the current academic realization; ACT-02/ACT-05 only as institution/RBAC-authorizable variants; internal scheduled event for automation | Produce traceable forecasts with a declared horizon |
|CU-04| View prioritized alerts |ACT-02/ACT-05, subject to institutional authorization/RBAC | View and review prioritized alerts |
|CU-05| Manage inventory in real time |ACT-02/ACT-05| Register, validate and consult inventory |

`CU-06 Evaluate usability with SUS` is a sixth academic specification required by the rubric. It is an external validation activity and does not imply that DeepPharma implements a SUS module.

This separation is an explicit academic decision: `CU-06` will have its own specification, scenarios and traceability, but will be classified as a product validation activity.

## 5. Confirmed refinements

- `CU-05` remains a complete academic specification and is refined into registration, validation and querying according to actual objectives. Auto-discovery will not artificially become a stand-alone actor or use case.
- `CU-02` separates model training and evaluation from `CU-03`, which represents operational inference.
- `CU-04` will be refined into querying, filtering, detail, acknowledgment and export when each element represents a reusable and traceable objective.
- MVP notification is simulated/logged only: the system records the attempted notification and its result, without institutional delivery. Real delivery through `EXT-03` is outside MVP and requires an explicit contract.
- Internal timers and automations are not external actors.

## 6. Assumptions for the current business-process model

The following assumptions are live model inputs, not confirmed institutional
facts. They must remain visible until a source or stakeholder validation
replaces them:

- `ASM-01`: the pharmacist records or consults current stock.
- `ASM-02`: the pharmacy administrator can record or consult stock within an
  assigned operational scope.
- `ASM-03`: stock review can reveal a replenishment need.
- `ASM-04`: a replenishment request is handled by a central warehouse or
  procurement process outside DeepPharma.
- `ASM-05`: SALMI or another existing system may support stock registration,
  subject to an authorized integration contract.
- `ASM-06`: an unavailable medicine may require an operational response or
  alternative, but DeepPharma does not decide clinical treatment.

## 7. Pending and required evidence

- Confirm permissions, contract and SALMI integration format.
- Verify availability, stability and license of the historical source of the Open Data Portal.
- Confirm the matrix of roles and permissions with stakeholders.
- Validate whether `ACT-01` and `ACT-05` have overlapping capabilities.
- Derive the general diagram of use cases from this catalog.
