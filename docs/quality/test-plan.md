# Test Plan

**Version:** 0.1
**Status:** Proposed strategy; catalog designed and execution pending
**Sources:** `SRC-01`, `SRC-15`, requirements, and scenario catalog

## 1. Objective

Verify that DeepPharma meets functional requirements, business rules, and
quality attributes through traceable tests executed with evidence.

## 2. Levels

- **Unit:** isolated functions, classes, and rules.
- **Integration:** interaction among persistence, services, adapters, and components.
- **System:** complete use-case flows.
- **Acceptance:** fulfillment of scenarios and actor needs.

Level selection is governed by `docs/decisions/DEC-007-estrategia-de-pruebas.md`.

## 3. Techniques

- Equivalence partitioning.
- Boundary-value analysis.
- Decision tables.
- State transition.
- Black-box testing.
- White-box testing.
- Branch coverage.
- Regression testing.
- Exploratory testing.

## 4. Additional Types

- Data integrity.
- Performance.
- Security and authorization.
- Accessibility.
- Usability.
- Compatibility.
- Failure recovery.
- Data quality.
- ML model evaluation.
- Experiment reproducibility.

## 5. Priority

1. Main scenarios from `CU-01` to `CU-05`.
2. Data, authorization, prediction, and alert exceptions.
3. Integration and model scenarios.
4. `CU-06` and SUS evaluation.
5. Candidate extension cases.

## 6. Minimum Evidence

Each execution must retain:

- identifier;
- date and environment;
- code version;
- input data;
- steps;
- expected result;
- actual result;
- status;
- evidence;
- associated defect, if any.

A test will not be marked as passed without verifiable execution.
