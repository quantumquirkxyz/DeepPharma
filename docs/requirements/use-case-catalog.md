# Catalog of use cases

**Version:** 0.1
**Status:** Provisional catalog under refinement; not approved
**Fountain:**`SRC-01`,`SRC-04`,`SRC-05`and grill-with-docs decisions

## Base academic use cases

| ID | Name | Classification | Status |
|---|---|---|---|
|CU-01| Record historical inventory data | Main functional | Specification in refinement |
|CU-02| Train and evaluate machine learning models | Main functional | Specification in refinement |
|CU-03| Generate shortage risk predictions | Main functional | Specification in refinement |
|CU-04| View and manage prioritized alerts | Main functional | Specification in refinement |
|CU-05| Manage inventory in real time | Main functional | Specification in refinement |
|CU-06| Evaluate system usability using SUS scale | Academic / external validation | Academic specification in refinement |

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

## Classification ofCU-06

`CU-06`is retained to meet the academic minimum of six specifications. It will be documented with flow, scenarios and traceability, but will not be included as core operational functionality of DeepPharma unless an explicit requirement to implement an SUS module is approved.

## Preliminary dependencies

-`CU-01`provides data for`CU-02`.
-`CU-02`produces approved models for`CU-03`.
-`CU-03`produces predictions that feed`CU-04`.
-`CU-05`provides operational data for`CU-03`and may receive shares derived from`CU-04`.
-`CU-06`evaluates the product and its interfaces, not the operational inventory process.
- The cases`CU-07`to`CU-19`They will only be consolidated after verifying that they have their own objective and are not internal steps of the base cases.
