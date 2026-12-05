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
| Days of coverage | Estimated time during which available stock covers expected consumption; base formula is accepted by ADR-057 while operational parameters remain pending | Base formula accepted; parameters and validation pending |
| Replenishment time / lead time | Time between a replenishment request and the medicine's effective availability | Regulatory source pending |
| Stockout | Situation in which availability does not satisfy demand or the defined operational threshold | Verifiable criterion required |
| Risk level (`risk_level`) | `CRITICO`, `MEDIO`, `OK` or `INDETERMINADO`; classification is separate from result/run state | Threshold validation pending |
| Risk origin (`risk_origin`) | `MODELO_ML` or `FALLBACK_DETERMINISTA`; identifies how the result was produced | Accepted distinction; operational use pending |
| Risk result state (`risk_result_state`) | `PENDIENTE`, `CALCULADO`, `INDETERMINADO` or `FALLBACK_DETERMINISTA` | Accepted distinction; operational validation pending |
| Run state (`run_state`) | MVP: `PENDIENTE`, `EJECUTANDO`, `COMPLETADO` or `FALLIDO`. `COMPLETADA_CON_LIMITACIONES` and `BLOQUEADO` are `<<propuesto>>`/`<<diferido>>` extensions of ADR-005 | MVP contract accepted; future extension deferred |
| Alert state (`alert_state`) | `NUEVA`, `RECONOCIDA`, `EN_REVISION`, `RESUELTA` or `DESCARTADA`, according to ADR-018 | Accepted for MVP; transition permissions pending |
| Inventory state (`inventory_state`) | `ACTUAL` or `DESACTUALIZADO` | Accepted distinction; currency policy pending |
| Critical risk | Risk level requiring priority attention | Validation of threshold pending |
| Medium risk | Intermediate risk level requiring follow-up | Validation of threshold pending |
| OK risk | Risk level with no operational risk under a validated rule | Validation of threshold pending |
| Deterministic operational-risk baseline | Versioned deterministic rule supporting operational anticipation without claiming ML performance or clinical prediction | Accepted for MVP; non-clinical |
| Dataset | Immutable load of records with source, version, status, and validation errors | Accepted for MVP |
| Validation status | Technical result of reviewing a dataset: `VALIDO` or `RECHAZADO` | Accepted for MVP |
| Alert management | Audited transition of an alert's status performed by an authorized actor | Accepted for MVP |
| Prediction | Result calculated by a model or explicitly identified fallback for a defined future horizon | Conceptually confirmed |
| Alert | Actionable notification derived from a risk condition | Conceptually confirmed |
| Approved model | Model version that meets evaluation criteria and may be used for inference | Criteria pending |
| ML experiment | Reproducible training or evaluation run with dataset, configuration, seed, and metrics | Accepted for MVP |
| Retired ML model | Model that retains its history but can no longer be selected for new inference | Accepted for MVP |
| Training | Process of fitting a model with available historical data | Conceptually confirmed |
| Inference | Execution of an approved model on data to produce predictions | Conceptually confirmed |
| Public data | Data whose publication and reuse are authorized | License verification required |
| Synthetic data | Artificially generated data for development or demonstration that does not represent identifiable real records | Conceptually confirmed |
| Institutional data | Data provided by an institution and subject to authorization and use restrictions | Conceptually confirmed |
| Single cutover / corte único | One coordinated contract transition in which incompatible contracts are replaced together rather than supported through a compatibility period | Accepted for reorganization; execution plan pending |
| Technical gate | Reproducible validation with retained evidence for platform or bundle behavior | Accepted for reorganization; gate set pending |
| Academic gate | Evidence-backed validation of approved academic requirements and design deliverables | Accepted for reorganization; rubric mapping pending |
| Institutional production | Separately authorized and evidenced operational deployment; it is not inferred from local technical or academic validation | Accepted separation; institutional criteria pending |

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

## States and parameter caveat

ADR-057 accepts the base coverage formula and rolling-consumption concept. The 30-day horizon, denominator units/periodicity, the `<10`, `10–20`, and `>20` day examples, and the 10-minute, 2-second, and 5-minute values are illustrative scenario parameters or evaluation objectives. They are not institutional rules, SLOs, or approved acceptance thresholds. Their validation requires the clarifications and hypotheses recorded in `docs/requirements/clarifications.md`.

## Critical open items

- Formally define the stockout target variable.
- Confirm consumption units, periodicity, and quality.
- Define the days-of-coverage formula.
- Confirm risk thresholds and whether they are configurable.
- Confirm the prediction horizon and operational tolerance.
- Identify the institutional sources that authorize medicines, centers, and replenishment times.
- Define final platform/bundle contracts, migration-window authority, downtime,
  rollback criteria, and institutional-production acceptance criteria.
