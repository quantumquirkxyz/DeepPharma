# M7 Data, ML and Jobs

**Spec metadata**

- Milestone: M7 Datos ML y Jobs
- Type: Epic; initiative: Datos/ML; area: Data
- Owner: quantumquirkxyz
- Priority: P1 High; risk: R1 High; effort: XL
- Requirement IDs: RF-01, RF-02, RF-07, RF-08, RF-10, RF-11, RNF-01, RNF-02, RNF-07, RNF-08, RNF-10
- Use cases: CU-01, CU-02, CU-07, CU-08, CU-10, CU-11
- ADRs: ADR-008, ADR-009, ADR-015, ADR-016, ADR-017, ADR-023, ADR-026, ADR-027
- Project: #32
- Next consumer: `to-tickets` (after approval; no tickets are created by this publication)

## Goals

- Make data intake, preprocessing, evaluation, model lifecycle and asynchronous jobs reproducible, leakage-safe and evidence-producing.
- Preserve an auditable handoff from requirements to architecture, implementation and validation.

## Non-goals

- No institutional generalization, real-world clinical model, external registry, or production monitoring claim.
- This spec does not authorize direct changes to `main`, production deployment or institutional acceptance.

## User Stories

- As an ML engineer, I want the same inputs and configuration to reproduce a result.
- As a reviewer, I want model claims separated from deterministic fallback and academic evidence.

## Scope

Validated dataset versions, temporal validation, registered configuration/seeds, metrics and limitations, fallback, registry lifecycle, drift observations, queue semantics and academic evaluation handoff.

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
- Use synthetic/public/authorized data with immutable provenance; require dataset/configuration/seed/artifact digests; use temporal split and explicit leakage checks; run durable jobs with leases, retries, cancellation and idempotency.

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

- M6 is the preceding parent milestone.
- Relevant ADRs, requirement documents, source artifacts and Project metadata must remain available and digest-verified.

## Rollback

- For incompatible contract changes, take and verify a backup, declare the controlled downtime window, execute one cutover, validate post-cutover, and restore the verified backup if any gate fails. Local development changes must be revertible without data loss.

## Implementation Decisions

- Use synthetic/public/authorized data with immutable provenance; require dataset/configuration/seed/artifact digests; use temporal split and explicit leakage checks; run durable jobs with leases, retries, cancellation and idempotency.
- Reuse existing repository seams before introducing a new abstraction; any new seam requires an ADR or explicit design evidence.

## Acceptance Criteria

- [ ] A run records dataset, schema, configuration, seed, environment, artifact digest and metrics.
- [ ] Temporal validation and leakage checks reject invalid training/evaluation inputs.
- [ ] Model lifecycle events are approval-gated, hash-linked and auditable.
- [ ] Jobs support bounded retries, lease recovery, cancellation and idempotency.
- [ ] Drift and performance evidence remains distinct from production availability or clinical validity.

## Validation Notes

- SC-01 through SC-08 were applied independently to every acceptance criterion: independently verifiable, atomic, observable, bounded, traceable, unambiguous, non-placeholder and vocabulary-consistent.
- SC-09 through SC-14 pass for goal/non-goal coverage, explicit test seam, justified decisions, owned risks, ticket readiness and repository vocabulary.
- Source provenance is captured in the paired RequirementsArtifact JSON; PDF sources are design evidence only.
- Open institutional decisions remain visible and block institutional release claims, not publication of this parent spec.
- Publication approval: explicit user approval for exactly 10 specs, Project/milestones/labels configuration, and no tickets.
