# M4 Contracts

**Spec metadata**

- Milestone: M4 Contratos
- Type: Epic; initiative: Plataforma; area: API
- Owner: quantumquirkxyz
- Priority: P0 Critical; risk: R1 High; effort: L
- Requirement IDs: RF-03, RF-04, RF-07, RF-09, RF-12, RF-14, RNF-09, RNF-14, RNF-20
- Use cases: CU-03, CU-04, CU-07, CU-09, CU-12, CU-15, CU-19
- ADRs: ADR-002, ADR-004, ADR-011, ADR-018, ADR-046, ADR-057
- Project: #32
- Next consumer: `to-tickets` (after approval; no tickets are created by this publication)

## Goals

- Define versioned, observable and reversible contracts across API, domain states, data validation, adapters and asynchronous execution.
- Preserve an auditable handoff from requirements to architecture, implementation and validation.

## Non-goals

- No incompatible contract rollout, real SALMI credentials, unbounded payloads, or silent compatibility layer.
- This spec does not authorize direct changes to `main`, production deployment or institutional acceptance.

## User Stories

- As an API consumer, I want deterministic schemas and structured errors.
- As an operator, I want retries and failures to be idempotent and auditable.

## Scope

Specify `/api/v1`, OpenAPI, structured traceId errors, pagination/limits, idempotency, domain state machines, adapter contract, dataset schema/versioning and event/audit payloads.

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
- Use OpenAPI and versioned `/api/v1` as the API seam; use explicit typed states rather than overloaded booleans; perform incompatible changes through one controlled cutover with backup, downtime and restore rollback.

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

- M3 is the preceding parent milestone.
- Relevant ADRs, requirement documents, source artifacts and Project metadata must remain available and digest-verified.

## Rollback

- For incompatible contract changes, take and verify a backup, declare the controlled downtime window, execute one cutover, validate post-cutover, and restore the verified backup if any gate fails. Local development changes must be revertible without data loss.

## Implementation Decisions

- Use OpenAPI and versioned `/api/v1` as the API seam; use explicit typed states rather than overloaded booleans; perform incompatible changes through one controlled cutover with backup, downtime and restore rollback.
- Reuse existing repository seams before introducing a new abstraction; any new seam requires an ADR or explicit design evidence.

## Acceptance Criteria

- [ ] Each public operation has request/response/error schemas, limits, authorization and traceability.
- [ ] Mutations that may retry require idempotency keys and deterministic duplicate handling.
- [ ] Adapter timeout, incompatible response and recovery are explicit contract outcomes.
- [ ] Domain states distinguish `INDETERMINADO`, `DESACTUALIZADO`, `ERROR`, `VACIO`, fallback and failure.
- [ ] Contract tests cover valid, invalid, unauthorized, stale and retry paths.

## Validation Notes

- SC-01 through SC-08 were applied independently to every acceptance criterion: independently verifiable, atomic, observable, bounded, traceable, unambiguous, non-placeholder and vocabulary-consistent.
- SC-09 through SC-14 pass for goal/non-goal coverage, explicit test seam, justified decisions, owned risks, ticket readiness and repository vocabulary.
- Source provenance is captured in the paired RequirementsArtifact JSON; PDF sources are design evidence only.
- Open institutional decisions remain visible and block institutional release claims, not publication of this parent spec.
- Publication approval: explicit user approval for exactly 10 specs, Project/milestones/labels configuration, and no tickets.
