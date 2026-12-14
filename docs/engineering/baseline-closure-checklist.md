# Documentation Refinement Closure Checklist

**Status:** Criterion accepted; checklist execution pending
**Date:** 2026-11-25

## Closure condition

Documentation refinement may close when there is consistency among:

- `CONTEXT.md`;
- accepted ADRs and explicitly marked proposals;
- requirements, rules, actors, and use cases;
- architecture, data, security, and operations;
- constitution, spec, plan, and SDD tasks;
- traceability matrix;
- evidence catalog and register.

## Verdict rules

1. A pending external decision does not invalidate technical consistency if it is
   identified, assigned, and linked to its impact.
2. An unexecuted test cannot be marked as passed.
3. An implementation gap must be distinguished from a documentation defect.
4. The verdict must list blockers for implementation, publication, and
   production separately.
5. Documentation closure does not by itself authorize Issues, Milestones,
   Projects, branches, or PRs; those steps require a subsequent decision.

## Minimum evidence

- `git diff --check`;
- JSON artifact validation;
- rendering of PlantUML sources;
- backend and frontend gates;
- review of references and statuses;
- final report with open items, owners, and impact.

## Technical evidence gates

These gates preserve the requirements formerly referenced by the evaluation criteria and
Follow-up 3, expressed as repository controls rather than as unsupported
execution claims:

1. **Requirements gate:** every selected use case has stable rules, scenarios,
   acceptance criteria, and bidirectional traceability.
2. **Realization gate:** each design source and generated view expresses the
   same scenario, with receivers, responsibilities, and failure paths visible.
3. **Architecture gate:** logical, process, deployment, and data views agree on
   boundaries; proposed integrations and nodes are labelled as unimplemented.
4. **Evidence gate:** each acceptance criterion records its execution status,
   reproducible oracle, source artifact, and limitations. A designed case is
   never converted into a pass result.
5. **Consistency gate:** generated diagrams, manifests, links, and technical
   references are validated together before closure.
