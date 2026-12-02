# DeepPharma Domain Glossary

**Status:** Controlled draft pending stakeholder validation
**Version:** 0.2
**Source:** Academic context, SDD, and ADR-002–ADR-004

| Term | Provisional definition | Status |
| --- | --- | --- |
| Medicine | Essential-medicines-list product whose availability is controlled at a health center | Official source pending |
| Health center | Facility where medicine inventory is stored, dispensed, or recorded | Validation pending |
| Historical inventory | Dated records of stock and consumption used for analysis and training | Conceptually confirmed |
| Current inventory | Most recently known stock status by medicine and health center | Conceptually confirmed |
| Stock | Quantity of a medicine available at a given time | Unit and rules pending |
| Consumption | Quantity used or dispensed during a period | Source and periodicity pending |
| Days of coverage | Estimated time during which available stock covers expected consumption | Formula pending |
| Replenishment time / lead time | Time between a replenishment request and the medicine's effective availability | Regulatory source pending |
| Stockout | Situation in which availability does not satisfy demand or the defined operational threshold | Verifiable criterion required |
| Critical risk | Risk classification requiring priority attention | Validation of threshold pending |
| Medium risk | Intermediate classification requiring follow-up | Validation of threshold pending |
| OK risk | Classification with no operational risk under the current threshold | Validation of threshold pending |
| Deterministic operational-risk baseline | Versioned deterministic rule supporting operational anticipation without claiming ML performance or clinical prediction | Accepted for MVP; non-clinical |
| Dataset | Immutable load of records with source, version, status, and validation errors | Accepted for MVP |
| Validation status | Technical result of reviewing a dataset: `VALIDO` or `RECHAZADO` | Accepted for MVP |
| Alert management | Audited transition of an alert's status performed by an authorized actor | Accepted for MVP |
| Prediction | Result calculated by a model for a defined future horizon | Conceptually confirmed |
| Alert | Actionable notification derived from a risk condition | Conceptually confirmed |
| Approved model | Model version that meets evaluation criteria and may be used for inference | Criteria pending |
| ML experiment | Reproducible training or evaluation run with dataset, configuration, seed, and metrics | Accepted for MVP |
| Retired ML model | Model that retains its history but can no longer be selected for new inference | Accepted for MVP |
| Training | Process of fitting a model with available historical data | Conceptually confirmed |
| Inference | Execution of an approved model on data to produce predictions | Conceptually confirmed |
| Public data | Data whose publication and reuse are authorized | License verification required |
| Synthetic data | Artificially generated data for development or demonstration that does not represent identifiable real records | Conceptually confirmed |
| Institutional data | Data provided by an institution and subject to authorization and use restrictions | Conceptually confirmed |

## Terms that must not be conflated

- **Stock** is not synonymous with **days of coverage**.
- **Prediction** is not synonymous with **alert**: a prediction may not generate an alert.
- **Training** is not synonymous with **inference**.
- **Observed stockout** is not automatically the same as **predicted risk**.
- **External actor** is not synonymous with **internal automatic process**.
- **Risk baseline** is not synonymous with an **approved ML model** or clinical accuracy.

## Vocabulary rule

`Medicamento`, `Centro de salud`, `Inventario`, `Stock`, and `Desabastecimiento`
retain provisional operational definitions for the synthetic MVP. They must not
be interpreted as normative or institutional definitions until an official
source is incorporated.

## Critical open items

- Formally define the stockout target variable.
- Confirm consumption units, periodicity, and quality.
- Define the days-of-coverage formula.
- Confirm risk thresholds and whether they are configurable.
- Confirm the prediction horizon and operational tolerance.
- Identify the institutional sources that authorize medicines, centers, and replenishment times.
