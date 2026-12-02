# Formal academic submission structure

**Status:** Canonical conceptual/theoretical final-project structure.

## Canonical scope

The final project is a conceptual and theoretical academic submission. It
specifies, models, and evaluates the proposed solution on paper; it is not a
software implementation or a platform delivery.

The following are explicitly out of scope: source code, an API, frontend or
backend implementation, a deployable platform, real deployment, CI/CD, and
execution metrics. Any technical implementation proposal is only a documented
future extension and must not be presented as a delivered project artifact.

## Official structure

1. **First sheet:** institution, course, project, members, version, date, and
   scope statement.
2. **Introduction:** problem, context, motivation, objectives, assumptions, and
   limitations.
3. **Use cases:** traceability matrix, general use-case model, six use-case
   specifications, two scenarios for the selected case, and prototypes.
4. **Architecture:** architecture description, use-case view, class diagrams,
   sequence diagrams, collaboration diagrams, logical view, and deployment
   (puesta en marcha) view.
5. **Theoretical test cases:** test designs derived from requirements and
   scenarios, including inputs, expected results, and evidence to collect.
6. **Lessons learned:** reflections, limitations, and future work.
7. **References:** complete and traceable academic and technical sources.
8. **Glossary:** project and domain terms used in the submission.
9. **Appendices:** supporting matrices, specifications, diagrams, prototypes,
   source register, and other traceability material.
10. **Signed co-evaluation:** individual peer evaluation completed and signed by
    each required member.

## Interpretation of views

The deployment/puesta en marcha view is a theoretical architecture view. It may
describe conceptual nodes, connections, responsibilities, and constraints, but
it does not claim that those nodes were provisioned or that the system was
deployed. Class, sequence, and collaboration diagrams describe the modeled
realization of the selected use cases; they are not evidence of implemented
classes, running services, or executable interactions.

## Evidence rule

Theoretical test cases must be labeled as designed cases. They may state
expected outcomes and the evidence that a future implementation would collect,
but must not report executed results, performance metrics, surveys, ML results,
or institutional claims that do not have verifiable evidence. No result may be
invented to make a design appear executed.
