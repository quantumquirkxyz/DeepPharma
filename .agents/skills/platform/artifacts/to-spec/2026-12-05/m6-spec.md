# M6 Frontend

**Spec metadata**

- Milestone: M6 Frontend
- Type: Epic; initiative: Experiencia; area: Frontend
- Owner: quantumquirkxyz
- Priority: P1 High; risk: R2 Medium; effort: L
- Requirement IDs: RF-03, RF-04, RF-05, RF-12, RF-13, RF-14, RF-16, RF-17, RNF-04, RNF-12, RNF-22
- Use cases: CU-03, CU-04, CU-05, CU-12, CU-13, CU-14, CU-15, CU-17, CU-18
- ADRs: ADR-006, ADR-018, ADR-023, ADR-028, ADR-048, ADR-058
- Project: #32
- Next consumer: `to-tickets` (after approval; no tickets are created by this publication)

## Goals

- Provide an accessible, transparent dashboard experience for inventory, risk, alerts, reports and administration within the authorized scope.
- Preserve an auditable handoff from requirements to architecture, implementation and validation.

## Non-goals

- No automated clinical decision, institutional notification delivery, hidden color-only state, or browser claim without execution evidence.
- This spec does not authorize direct changes to `main`, production deployment or institutional acceptance.

## User Stories

- As a pharmacist, I want to understand risk origin, freshness and limitations before acting.
- As an evaluator, I want keyboard-accessible screens with distinguishable empty, error and stale states.

## Scope

Next.js screens, loading/empty/error/stale/indeterminate states, alert detail/review, inventory and reports, dataset/model/admin panels, accessibility and visible provenance/limitations.

## Actors

- Pharmacist; Pharmacy Manager; System Administrator; ML Engineer; Academic Evaluator; External Source Adapter; Release Owner

## Functional Requirements

- All behavior must be traceable to the requirement IDs and use cases above.
- The seam must preserve provenance, explicit state, authorization and failure evidence.
- Synthetic, public or authorized data is allowed; unapproved institutional data is not.

## Non-functional Requirements

- Acceptance metrics are measured in an explicitly documented environment. Initial MVP benchmark objectives are inventory read p95 <= 500 ms, 1,000-row validation p95 <= 2 s, >= 10 requests/s and >= 99% benchmark availability; these are not production SLOs.
- Reproducibility, auditability, maintainability, accessibility and security are acceptance properties, not informal aspirations.

## Domain Model

- Core concepts: Inventory, DatasetVersion, ValidationRun, RiskRun, Prediction, Alert, ModelVersion, Job, AuditEvent, SourceAdapter, User, Role, Scope, EvidenceArtifact, ReleaseCandidate.
- State is explicit: current/stale/indeterminate/error/empty, run lifecycle, alert lifecycle, model lifecycle, evidence status and workflow state are independent dimensions.

## Architecture

- Layered modular monolith: presentation, application, domain, infrastructure, data/ML internal contracts and external adapters.
- Data plane owns persisted domain facts and provenance; execution plane owns jobs, retries, idempotency, observability and operational controls.
- Use existing frontend routes/components and API contracts; make state text/icon explicit in addition to WCAG colors; keep suggestion distinct from automatic action; evaluate through component and browser seams.

## UI / Screens

- Applicable screens expose loading, empty, error, stale and indeterminate states with text or icon in addition to color.
- Applicable administrative or review surfaces expose actor, scope, evidence, limitations and audit outcome.

## API / Contracts

- Public API uses versioned `/api/v1`, OpenAPI, structured errors with `traceId`, pagination and documented collection limits.
- Mutating operations that may be retried use an idempotency key and deterministic duplicate behavior.
- Contract changes use one cutover when incompatible; no silent transitional compatibility.

## Data / Migrations

- Persist provenance, versions, status, timestamps, actor/scope and evidence references.
- Migrations are forward-reviewed, backup-protected and reversible through restoration for incompatible changes.

## Security

- Authentication, deny-by-default authorization, scope checks, least privilege, immutable audit events, redacted observability, synthetic/public/authorized data only, and no clinical or institutional-production claim.

## Tests

- Contract tests at the highest existing seam, API integration tests for /api/v1, deterministic fixtures, migration/backup-restore checks, focused UI tests, accessibility checks, security negative tests, and reproducibility evidence.
- Scenario coverage includes valid, invalid, unauthorized, stale/empty/indeterminate, timeout, retry, rollback and evidence-gap paths applicable to this milestone.

## Metrics

- Acceptance metrics are measured in an explicitly documented environment. Initial MVP benchmark objectives are inventory read p95 <= 500 ms, 1,000-row validation p95 <= 2 s, >= 10 requests/s and >= 99% benchmark availability; these are not production SLOs.
- Record volume, environment, percentile, configuration, seed, traceId and evidence digest with every measurement.

## Risks / Open Questions

- Institutional decisions remain release blockers: Institutional source/unit, shortage horizon, role scopes, retention policy, SALMI contract, performance environment, SUS protocol, input format and institutional dataset remain open per docs/requirements/clarifications.md. They block institutional claims and release, not this planning spec.
- No current blocker prevents publication of this approved planning spec; any later institutional gate must preserve the owner and decision trail.

## Dependencies

- M5 is the preceding parent milestone.
- Relevant ADRs, requirement documents, source artifacts and Project metadata must remain available and digest-verified.

## Rollback

- For incompatible contract changes, take and verify a backup, declare the controlled downtime window, execute one cutover, validate post-cutover, and restore the verified backup if any gate fails. Local development changes must be revertible without data loss.

## Implementation Decisions

- Use existing frontend routes/components and API contracts; make state text/icon explicit in addition to WCAG colors; keep suggestion distinct from automatic action; evaluate through component and browser seams.
- Reuse existing repository seams before introducing a new abstraction; any new seam requires an ADR or explicit design evidence.

## Acceptance Criteria

- [ ] Core screens render inventory, risk, alerts, reports and role-scoped administration from versioned contracts.
- [ ] Loading, empty, error, stale and indeterminate states are distinct and actionable.
- [ ] Alert details show origin, date, version, coverage, limitations and auditable transitions.
- [ ] Keyboard, semantic, contrast and non-color state checks pass for evaluated screens.
- [ ] The UI does not imply clinical certainty or institutional integration.

## Validation Notes

- SC-01 through SC-08 were applied independently to every acceptance criterion: independently verifiable, atomic, observable, bounded, traceable, unambiguous, non-placeholder and vocabulary-consistent.
- SC-09 through SC-14 pass for goal/non-goal coverage, explicit test seam, justified decisions, owned risks, ticket readiness and repository vocabulary.
- Source provenance is captured in the paired RequirementsArtifact JSON; PDF sources are design evidence only.
- Open institutional decisions remain visible and block institutional release claims, not publication of this parent spec.
- Publication approval: explicit user approval for exactly 10 specs, Project/milestones/labels configuration, and no tickets.
