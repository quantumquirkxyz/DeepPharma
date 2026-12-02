# Catalog of actors and objectives

**Status:** Draft validated by grill-with-docs
**Version:** 0.1
**Source:** DeepPharma academic baseline and confirmed team decisions
**Last update:** 2026-11-25

## 1. Purpose

This catalog identifies the external actors that interact with DeepPharma, their objectives and their limits of responsibility. It is the prior source to the general use case model.

DeepPharma includes inventory ingestion and validation, training and operational use of predictive models, risk and alert generation, dashboard consultation, and inventory updating. It does not include SALMI's internal operation, the administrative purchasing decision, the physical delivery of medications or clinical patient care.

## 2. Human actors

| ID | Actor | Main objective | Responsibilities |
| --- | --- | --- | --- |
|ACT-01| System Administrator | Maintain DeepPharma technical configuration and operation | Users, configuration, integrations and operational support |
|ACT-02| Pharmacist | Anticipate and respond to the risk of shortages | Update inventory, consult alerts, review risks and act according to procedures |
|ACT-03| Machine Learning Engineer | Train, evaluate and record predictive models | Prepare data, run training, evaluate models and approve releases |
|ACT-04| Usability evaluator | Evaluate the usability of the product | Coordinate and analyze the SUS evaluation as an external activity |
|ACT-05| Pharmacy Manager | Manage inventory operation and pharmacy alerts | Monitor inventory, alerts and reports in your area |

`ACT-01` and `ACT-05` are independent actors. Generalization is not established until there is evidence that one inherits the capabilities of the other.

The main value actor is `ACT-02` Pharmacist.

## 3. External systems

| ID | Actor | Interaction | Status |
| --- | --- | --- | --- |
|EXT-01| SALMI | Potential Inventory Sync Source or Destination | Target integration; pending technical contract |
|EXT-02| Panama Open Data Portal | Provides historical data for`CU-01`| target source; API or stable format pending verification |
|EXT-03| mail service/notifications| Deliver critical risk notifications | Initial functional scope |

SALMI's lack of technical contract is a risk and a restriction. The first MVP will not assume direct access to SALMI; You may use authorized synthetic or public data and adapters.

The data from the Open Data Portal must record origin, version, download date and quality controls. Public, synthetic and institutional data will be distinguished.

## 4. High-level use cases

| ID | Use case | Initiating actor | Objective |
| --- | --- | --- | --- |
|CU-01| Record historical inventory data |ACT-01| Load, validate and prepare historical data |
|CU-02| Train and evaluate ML models |ACT-03| Compare and register an approved model |
|CU-03| Generate risk predictions | DeepPharma / authorized actor on demand | Produce daily forecasts with defined horizon |
|CU-04| View prioritized alerts |ACT-02/ACT-05| View and manage actionable alerts |
|CU-05| Manage inventory in real time |ACT-02/ACT-05| Register, validate and consult inventory |

`CU-06 Evaluate usability with SUS` is retained as an external academic assessment use case to meet the minimum of six specifications. It is not part of the main functional model, nor does it imply that DeepPharma implements a SUS module.

This separation is an explicit academic decision: `CU-06` will have its own specification, scenarios and traceability, but will be classified as a product validation activity.

## 5. Confirmed refinements

- `CU-05` will be refined into registration, validation, querying, synchronization and threshold detection according to actual objectives. Auto-discovery will not artificially become a stand-alone actor or use case.
- `CU-02` separates model training and evaluation from `CU-03`, which represents operational inference.
- `CU-04` will be refined into querying, filtering, detail, acknowledgment and export when each element represents a reusable and traceable objective.
- Critical risk notification is part of the initial functional scope and is related to`EXT-03`.
- Internal timers and automations are not external actors.

## 6. Pending and required evidence

- Confirm permissions, contract and SALMI integration format.
- Verify availability, stability and license of the historical source of the Open Data Portal.
- Confirm the matrix of roles and permissions with stakeholders.
- Validate whether `ACT-01` and `ACT-05` have overlapping capabilities.
- Derive the general diagram of use cases from this catalog.
