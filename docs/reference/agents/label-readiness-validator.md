# Label and Readiness Validator

Deterministic validation contract for DeepPharma tracker work items. This is a
pre-publication check; it does not mutate GitHub and does not replace native
GitHub hierarchy or dependency relationships.

## Input

The validator consumes a work-item snapshot with:

- `level`: `parent-spec`, `sub-spec`, `ticket`, or `pr`;
- `labels`: the complete Issue or PR label list;
- `body`: headings and values from the work-item body;
- `parent`: the parent snapshot when the item has a parent;
- `blockedBy`: native prerequisite issue numbers;
- `hierarchy`: native parent/sub-issue relationship evidence.

Missing fields are validation failures, not inferred values.

## Label Rules

Every item must have exactly one label from each family:

| Family | Allowed values | Required |
|---|---|---|
| `type:*` | `type:spec` (parent specs), `type:sub-spec` (sub-specs), or `type:maintenance`, `type:feature`, `type:bug`, `type:architecture` (tickets and PRs) | all levels |
| `status:*` | `triage`, `needs-info`, `ready`, `in-progress`, `review`, `done`, `blocked`, `out-of-scope` | all levels |
| `priority:*` | `critical`, `high`, `medium`, `low`, `unknown` | parent specs, sub-specs, tickets |
| `risk:*` | `critical`, `high`, `medium`, `low`, `unknown` | parent specs, sub-specs, tickets |
| `area:requirements` | exact label | parent specs, sub-specs, tickets |

Duplicate labels in a family and unknown labels in a required family fail. A
`type:spec` or `type:sub-spec` item may not also use `type:documentation`.
PRs must preserve the linked ticket labels; a PR is never an independent source
of metadata.

## Hierarchy and Dependencies

- A sub-spec must have a native parent relation to its parent spec.
- A ticket must have a native parent relation to its sub-spec.
- A missing native relation fails; title text or Markdown links cannot substitute.
- A hierarchy relation is not a blocker. `blockedBy` is checked separately.
- `status:blocked` and `status:needs-info` require a corresponding explanation
  in the body.
- A ticket with unresolved `blockedBy` entries cannot be `status:ready`.

## Readiness Rules

`status:ready` is valid only when all of these body sections contain a concrete
value:

1. Requirements or acceptance criteria.
2. Seam.
3. Tests or test oracle.
4. Evidence expectation.
5. Blockers explicitly state `None` or are otherwise resolved.

An item cannot be ready when its parent is below `status:ready`, when the native
hierarchy is missing, or when any required section is absent. `status:blocked`
remains blocked even when its parent is ready.

## Result

The result contains `valid`, `level`, `errors`, `warnings`, and `rules`. Errors
are stable rule identifiers so reports can be compared without parsing prose.
The validator must emit a report even on failure and must never claim readiness
from partial evidence.

## Fixtures

The deterministic acceptance and failure fixtures are archived in
`.reports/checkpoints/label-readiness-validator-20261127.json`. The fixture
report records the rule IDs, expected outcomes, and validation command used.
