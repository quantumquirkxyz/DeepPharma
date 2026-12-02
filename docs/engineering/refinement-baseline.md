# Software Engineering Refinement Baseline

**Status:** Approved for MVP planning; does not certify production
**Rule:** this document does not authorize implementation or publication on GitHub.

## Decision blockers

These points remain open and will not be resolved by assumption:

- Resolved by `ADR-057`: 30-day rolling window, average daily consumption, and
  undefined coverage when no valid denominator exists.
- Resolved by `ADR-059`: minimum statuses for Dataset, Risk, Inventory, and
  Alerts.
- Resolved by `ADR-058`: initial, non-production benchmark objectives.
- Resolved by explicit decision: private Project and public repository.

Evidence gaps remain as traceable work. They do not authorize claims of
production, institutional, or clinical compliance.

## Objective

Close the context, decisions, requirements, architecture, models, quality,
risks, and documentation needed for a future spec to be publishable and its
tickets implementable without assumptions.

## Closure order

### R-01 Context and domain

- [x] Purpose and provisional scope of the MVP.
- [x] Actors and initial vocabulary.
- [x] Separation between the baseline, ML prediction, and operational alert.
- [x] Non-negative integer stock for the MVP.
- [x] Confirm integer units for the MVP.
- [x] Confirm the consumption formula and coverage days (`ADR-057`).

### R-02 Requirements

- [x] Initial functional requirements.
- [x] Initial non-functional requirements.
- [x] Preliminary use cases and scenarios.
- [x] Initial MVP criteria.
- [x] Audit the structure, preliminary duplicates, and requirement statuses.
- [x] Document the requirements review and classify items as academic/MVP/future.
- [x] Record conflicts, requirements without evidence, and owners in
  clarifications.
- [x] Consolidate the requirement–use case–scenario–test–code–documentary
  evidence matrix.

### R-03 Decisions and architecture

- [x] ADR for a layered modular monolith as the proposal.
- [x] ADR for validation before applying data.
- [x] ADR for a deterministic baseline.
- [x] ADR for a SALMI adapter.
- [x] Proposed ADRs for jobs, scope-based authorization, migrations, and
  retention.
- [x] Authorize the candidate architecture as an MVP technical decision;
  full baseline approval pending.
- [x] Consolidate duplicate ADRs under `docs/adr/`.
- [x] Document module, port, and adapter boundaries; implementation pending.

### R-04 Models

- [x] BCE/VOPC and selected realizations.
- [x] Preliminary logical data model.
- [x] Preliminary API model.
- [x] API–data–security review.
- [x] Architectural baseline review.
- [ ] Review consistency between the conceptual, logical, and physical models in code.
- [x] Complete the domain model and states (`ADR-059`).
- [x] Define documented import and error contracts; implementation pending.
- [x] Record the proposed physical model and candidate indexes.

### R-05 Quality and operations

- [x] Initial quality and risk scenarios.
- [x] Automated tracer-bullet tests.
- [x] Explicit record of executed and unexecuted evidence.
- [x] Proposed operational runbook and security model.
- [x] Evidence log and quality gaps.
- [x] Close out security, privacy, audit, and retention as technical proposals.
- [x] Define the integration, contract, and deployment strategy.
- [x] Define the evidence required for each requirement.
- [x] Meet the initial benchmark thresholds in the corrected HTTP evaluation
  environment (`.reports/execution/20261126/benchmark-approved-http-final.txt`);
  the previous measurement was superseded by an invalid harness.

### R-06 SDD and tracker

- [x] Local SDD constitution.
- [x] Local spec, plan, and tasks.
- [x] Governance index and work item format.
- [x] Review artifacts with a consistency analysis.
- [x] Approve the spec for MVP planning.
- [ ] Create the Milestone and GitHub Project.
- [ ] Publish the Spec Issue.
- [ ] Derive tickets with dependencies.

## Exit gate

The refinement phase ends only when:

1. no critical conflicts exist between documents;
2. every ambiguity has a decision or `[NEEDS CLARIFICATION]` marker;
3. every future task has a requirement and evidence;
4. ADRs have a status and decision-maker;
5. the architecture and models are aligned;
6. the user approves the baseline;
7. only then are tracker artifacts published.

## Do not do yet

- Do not create Issues, Milestones, Projects, or PRs.
- Do not create implementation branches.
- Do not present the current code as a finished product.
- Do not claim ML metrics, SALMI integration, or institutional evidence.
