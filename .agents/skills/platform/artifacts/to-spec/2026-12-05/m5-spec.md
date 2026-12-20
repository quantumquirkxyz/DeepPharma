# M5 Modular Backend

**Spec metadata**

- Milestone: M5 Backend modular
- Type: Epic; initiative: Plataforma; area: Backend
- Owner: quantumquirkxyz
- Priority: P1 High; risk: R1 High; effort: XL
- Requirement IDs: RF-01, RF-03, RF-04, RF-05, RF-07, RF-09, RF-10, RF-11, RF-14, RF-17, RF-18
- Use cases: CU-01, CU-03, CU-04, CU-05, CU-07, CU-09, CU-10, CU-11, CU-15, CU-18, CU-19
- ADRs: ADR-001, ADR-005, ADR-006, ADR-007, ADR-009, ADR-018, ADR-020, ADR-030
- Project: #32
- Next consumer: `to-tickets` (after approval; no tickets are created by this publication)

## Goals

- Deliver the modular backend capabilities behind the approved contracts while preserving domain isolation, auditability and reproducibility.
- Preserve an auditable handoff from requirements to architecture, implementation and validation.

## Non-goals

- No clinical prediction, institutional SALMI integration, production registry, deployment rollback marker mistaken for infrastructure rollback, or unapproved data.
- This spec does not authorize direct changes to `main`, production deployment or institutional acceptance.

## User Stories

- As a pharmacist, I want current inventory and actionable alerts within my authorized scope.
- As an ML engineer, I want reproducible runs, metrics and model lifecycle evidence.

## Scope

Inventory, dataset validation/preprocessing, deterministic fallback, model lifecycle, risk runs, alerts, reports, RBAC, simulated adapter, durable jobs, observability and migrations.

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
- Implement through existing FastAPI/SQLAlchemy/Alembic modules and internal contracts; keep deterministic fallback explicit; use durable idempotent jobs before external broker adoption; use append-only audit records and deny-by-default authorization.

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

- M4 is the preceding parent milestone.
- Relevant ADRs, requirement documents, source artifacts and Project metadata must remain available and digest-verified.

## Rollback

- For incompatible contract changes, take and verify a backup, declare the controlled downtime window, execute one cutover, validate post-cutover, and restore the verified backup if any gate fails. Local development changes must be revertible without data loss.

## Implementation Decisions

- Implement through existing FastAPI/SQLAlchemy/Alembic modules and internal contracts; keep deterministic fallback explicit; use durable idempotent jobs before external broker adoption; use append-only audit records and deny-by-default authorization.
- Reuse existing repository seams before introducing a new abstraction; any new seam requires an ADR or explicit design evidence.

## Acceptance Criteria

- [ ] Backend modules expose only the approved versioned contracts and reject unauthorized scope.
- [ ] Dataset and inventory paths preserve provenance, version, period, state and audit events.
- [ ] Risk runs identify model or deterministic fallback and preserve limitations.
- [ ] Model approval, promotion, retirement, drift and rollback markers are auditable.
- [ ] Migrations, job retries/cancellation/idempotency and readiness checks have automated evidence.

## Validation Notes

- SC-01 through SC-08 were applied independently to every acceptance criterion: independently verifiable, atomic, observable, bounded, traceable, unambiguous, non-placeholder and vocabulary-consistent.
- SC-09 through SC-14 pass for goal/non-goal coverage, explicit test seam, justified decisions, owned risks, ticket readiness and repository vocabulary.
- Source provenance is captured in the paired RequirementsArtifact JSON; PDF sources are design evidence only.
- Open institutional decisions remain visible and block institutional release claims, not publication of this parent spec.
- Publication approval: explicit user approval for exactly 10 specs, Project/milestones/labels configuration, and no tickets.
