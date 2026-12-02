# Use-Case Catalog Consistency Review

**Version:** 0.1
**Status:** Structural review completed; semantic validation pending
**Date:** 2026-11-25

## 1. Review criterion

A use case remains independent when it represents a value goal for an actor, with its own result, flow, permissions, and traceability. If it represents only a mandatory or reusable part of another goal, it is modeled as `include` or as internal behavior.

## 2. Results

| Use case | Preliminary decision | Rationale |
|---|---|---|
| CU-01 Register historical data | Independent | Administrative goal of incorporating a dataset |
| CU-02 Train and evaluate models | Independent | ML engineer goal and experiment cycle |
| CU-03 Generate predictions | Independent | Predictive operation with a scheduled or manual trigger |
| CU-04 View and manage alerts | Independent | Pharmacist's primary goal |
| CU-05 Manage inventory | Independent | Operational goal of recording inventory |
| CU-06 Evaluate SUS usability | Academic independent | Delivery requirement; external activity |
| CU-07 Validate data | Candidate independent / related to CU-01 | Own quality result and training gate |
| CU-08 Preprocess data | Candidate independent | Reproducible transformation before training |
| CU-09 Synchronize inventory | Candidate independent | External integration with its own contract and errors |
| CU-10 Evaluate models | Candidate refinement of CU-02 | May be an `include` of CU-02 if evaluation is always mandatory |
| CU-11 Register approved model | Candidate independent | Decision and lifecycle with its own permissions |
| CU-12 View explanation | Candidate independent | Explicit transparency goal for users |
| CU-13 View inventory | Candidate independent | Value query; may be separated from updating |
| CU-14 View alert details | Refinement of CU-04 | Probably an `include` or reusable goal |
| CU-15 Manage alert | Candidate independent | Own mutation, audit, and state transition |
| CU-16 Notify critical risk | Candidate `include` of CU-03 | Activated conditionally when a critical condition occurs |
| CU-17 Generate reports | Candidate independent | Query and export goal for administration |
| CU-18 Manage users and roles | Candidate independent | Administrative and security goal |
| CU-19 Configure integrations | Candidate independent | Administrative goal distinct from running synchronization |

## 3. Preliminary relationships

These relationships are not frozen until the specifications are reviewed:

- `CU-01` may include `CU-07` when registration always requires validation.
- `CU-07` may enable `CU-08` after approval.
- `CU-02` may include `CU-10` if evaluation is mandatory for every training run.
- `CU-03` may conditionally include `CU-16` when the level is critical.
- `CU-04` may include `CU-14` when an alert is selected.
- `CU-04` may relate to `CU-15` as an optional management extension.
- `CU-05` may relate to `CU-13` as a separate query if they have different goals.
- `CU-09` depends on `CU-19` to have a configured source.
- `CU-12` may extend `CU-14` when the user requests explainability.

## 4. Behaviors that should not be use cases

- Visually update the dashboard.
- Internally calculate a metric without an actor goal.
- Create an internal model instance.
- Apply an automatic transformation without an actor or independent result.
- Run an internal timer.
- Save a database row.
- Return a method result.

## 5. Modeling risks

- Too many use cases derived from internal steps.
- Confusing the academic specification for `CU-06` with an MVP feature.
- Duplicating alert queries between `CU-04` and `CU-14`.
- Duplicating inventory queries between `CU-05` and `CU-13`.
- Treating `CU-10` as independent without justifying the approval goal.
- Using `include` or `extend` only to complete the diagram.

## 6. Next validation

Before creating the definitive general diagram:

1. Review the specifications against one another.
2. Confirm relationships and dependencies.
3. Consolidate `RF`, `RNF`, and `RN` requirements.
4. Create the traceability matrix.
5. Draw the proposed model with justified relationships.

The consolidated structural review is in
`docs/requirements/use-case-review.md`. Questions requiring external knowledge
are recorded in
`docs/requirements/clarifications.md`.
