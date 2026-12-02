# Document Control

**Status:** Active
**Technical owner:** DeepPharma team
**Source authority:** `docs/sources/source-register.md`

## Allowed statuses

- `Borrador`: content under development.
- `Propuesta`: decision or artifact subject to review.
- `Aceptada`: decision authorized for the MVP.
- `Ejecutada`: evidence produced by a reproducible execution.
- `Archivada`: historical document that has been superseded.

## Rules

1. Every document declares its version, status, source, and scope.
2. A proposal is not presented as compliance.
3. A designed test is not presented as an executed test.
4. An institutional decision requires a source or external owner.
5. A superseded ADR must point to its successor ADR.
6. Requirement changes update affected use cases, traceability, architecture,
   and tests.
7. Official academic documents retain authority over professional extensions.

## Authority map

| Artifact | Authority |
|---|---|
| Rubric and minimums | official academic documents |
| Requirements and use cases | `docs/requirements/` after approval |
| Technical decisions | `docs/adr/` |
| Current context | `CONTEXT.md` |
| Tests and evidence | `docs/quality/` |
| SDD | `docs/spec/` |
| Refinement status | `docs/engineering/` |

## Review

The baseline review must verify that there are no contradictory documents,
dead references, falsely approved statuses, or results without evidence.
