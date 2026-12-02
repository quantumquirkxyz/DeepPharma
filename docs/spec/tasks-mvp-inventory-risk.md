# SDD Tasks — Inventory and Risk MVP

**Status:** Local draft; not yet GitHub tickets

| ID | Slice | Specification | Evidence |
|---|---|---|---|
| T-01 | Import | US-01, AC-01–AC-02 | schema, type, reference, and duplicate tests |
| T-02 | Dataset persistence | US-01, AC-04 | provenance/status migration and tests |
| T-03 | Safe rejection | US-01, AC-03 | rollback test with no inventory changes |
| T-04 | Valid application | US-01, AC-03–AC-04 | valid-load integration |
| T-05 | Versioned risk | US-02, AC-05–AC-07 | rule, version, and idempotency tests |
| T-06 | Auditable alerts | US-03, AC-08–AC-10 | permission and transition tests |
| T-07 | SALMI port | US-04, AC-11–AC-13 | simulated fixture and failure test |
| T-08 | Reproducible ML pipeline | US-02, AC-05–AC-06 | experiment, metrics, model, and limitations |
| T-09 | Simulated notifications | US-03/US-04, AC-08–AC-10, AC-14 | adapter, idempotency, failures, and auditing |
| T-10 | Final verification | All | matrix, gates, documentation, and divergence review |

## Execution Order

`T-01 → T-02 → T-03 → T-04 → T-05 → T-06 → T-07 → T-08 → T-09 → T-10`

Each task must remain small, be reversible, and end with executable evidence
before the next task begins.
