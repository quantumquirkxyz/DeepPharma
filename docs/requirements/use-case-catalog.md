# Catalog of use cases

**Version:** 0.1
**Status:** Canonical academic catalog under validation; requirements are not institutionally approved
**Source:** `SRC-01`, `SRC-04`, `SRC-05` and grill-with-docs decisions

## Base academic use cases

| ID | Name | Classification | Status |
|---|---|---|---|
| CU-01 | Record historical inventory data | Main functional | Academic specification under validation |
| CU-02 | Train and evaluate machine learning models | Main functional | Academic specification under validation |
| CU-03 | Generate shortage risk predictions | Main functional | Academic specification; continuity case for Follow-ups 2-3 |
| CU-04 | View and manage prioritized alerts | Main functional | Academic specification; continuity case for Follow-ups 2-3 |
| CU-05 | Manage inventory in real time | Main functional | Academic specification under validation |
| CU-06 | Evaluate system usability using SUS scale | Academic / external validation | Academic specification under validation |

## Additional candidate use cases

The following cases expand the model without renumbering or modifying the six base academic cases:

| ID | Name | Main actor | Status |
|---|---|---|---|
|CU-07| Validate inventory data | System Administrator / ML Engineer | Candidate |
|CU-08| Preprocess historical data | ML Engineer | Candidate |
|CU-09| Synchronize inventory with external source | System Administrator | Candidate |
|CU-10| Evaluate predictive models | ML Engineer | Candidate |
|CU-11| Register approved model | ML Engineer | Candidate |
|CU-12| Consult explanation of a prediction | Pharmacist/ML Engineer | Candidate |
|CU-13| Check current inventory | Pharmacist / Pharmacy Manager | Candidate |
|CU-14| Check alert details | Pharmacist / Pharmacy Manager | Candidate |
|CU-15| Recognize or manage an alert | Pharmacist / Pharmacy Manager | Candidate |
|CU-16| Report critical risk | mail service/notificaciones| Candidate |
|CU-17| Generate inventory and risk reports | Pharmacy Manager | Candidate |
|CU-18| Manage users and roles | System Administrator | Candidate |
|CU-19| Set up fonts and integrations | System Administrator | Candidate |

## Naming rules

- Identifiers are stable and are not reused.
- Names express objectives through infinitive verbs.
- Internal refinements do not change the high-level use case identifier.
- The scenarios will use`ESC-CUxx-nn`.
- The diagrams will use the prefix corresponding to the type of model.
- Use cases will be specified with the RUP template registered as`SRC-07`.

## Academic minimum

`CU-01` through `CU-06` are six academic specifications. `CU-03` and `CU-04` are the two refined continuity cases for Follow-ups 2-3; the other four remain valid specifications and are not “context only”. `CU-06` is an external academic validation activity and does not require an SUS module in the product.

## Preliminary dependencies

- `CU-01` provides data for `CU-02`.
- `CU-02` produces candidate/approved models for `CU-03`.
- `CU-03` produces predictions that feed `CU-04`.
- `CU-05` provides operational data for `CU-03`; `RF-05` remains owned by `CU-05`/`CU-13`.
- `RF-09` belongs to `CU-09`; `CU-03` may depend on data made available by that synchronization, but does not own the requirement.
- `CU-06` evaluates the product and its interfaces, not the operational inventory process.
- The cases`CU-07`to`CU-19`They will only be consolidated after verifying that they have their own objective and are not internal steps of the base cases.
