# Requirements review

**Status:** Documentary baseline for planning under validation; does not constitute
organization-provided or productive approval or certification.

## Documentary coverage

| Artifact | Coverage | Status |
|---|---|---|
| Needs and characteristics | 10 needs/characteristics | Present |
| Functional requirements |RF-01–RF-18| Baseline MVP approved; partial execution |
| Non-functional requirements |RNF-01–RNF-22| Approved as objectives; partial measurement |
| Business rules |RN-01–RN-22| Baseline MVP approved; pending evidence |
| Actors and objectives | ACT/EXTcataloged | In refinement |
| Use cases |CU-01–CU-19| Structured specifications |
| Scenarios | 87 scenarios | Designed, not executed |
| Tests |CP-CU01–CP-CU19| Designed, partial evidence |

## Quality rules applied

- Each requirement uses a stable identifier.
- Each requirement must have a case, scenario and test.
- Performance goals are not considered met without measurement.
- Organization-provided capacities do not become facts without a source.
- Candidate requirements are not confused with approved requirements.

## Findings

1. The initial matrix relates needs to requirements and scenarios, but the
   code column/evidence must be completed per slice.
2. RNF-02, RNF-03, RNF-04, RNF-05, RNF-13, RNF-16 and RNF-17 require environment,
   volume and measurement before setting goals.
3. RF-02, RF-10, RF-11 and RF-12 belong to the future ML cycle and should not
   present themselves as implemented by the deterministic baseline.
4. RF-09 and RF-18 depend on the contract and source configuration; SALMI
   remains simulated and continues as an explicit seam.
5. Detailed traceability for AC-01–AC-14 is in
   `docs/requirements/acceptance-traceability-mvp.md`; criteria that have not
   been executed remain verification tasks and block any
   affirmation of compliance.

## Approval

The project owner authorizes this documentary baseline to derive architecture,
MVP specifications and tickets. This authorization does not approve organization-provided
requirements. The `Partial` and `Not executed` criteria are future traceable work;
they are not presented as already implemented behavior. Where only diagrams, ADRs,
or specifications exist, the status is `designed`, `proposed`, or `documentary
evidence`, never an execution claim.

## Refinement decision

The requirements are classified into:

- `validation`: required evidence for the usability activity;
-`MVP`: required for functional bullet tracer;
-`future`: depends on unavailable data, contracts or decisions;
-`candidate` - requires approval before entering scope.
