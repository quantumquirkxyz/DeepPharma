# M9 Validation and Release

**Spec metadata**

- Milestone: M9 Validación y release
- Type: Epic; initiative: Calidad; area: Release
- Owner: quantumquirkxyz
- Priority: P0 Critical; risk: R0 Blocker; effort: XL
- Requirement IDs: RF-01..RF-18, RNF-01..RNF-22
- Use cases: CU-01..CU-19
- ADRs: ADR-007, ADR-010, ADR-012, ADR-014, ADR-022, ADR-023, ADR-035, ADR-051, ADR-058, ADR-062
- Project: #32
- Next consumer: `to-tickets` (after approval; no tickets are created by this publication)

## Goals

- Prove that the combined DeepPharma and Skills scope is ready for an approved release candidate without conflating local/academic completion with institutional production.
- Preserve an auditable handoff from requirements to architecture, implementation and validation.

## Non-goals

- No automatic production release, institutional authorization, clinical claim, or closure of unresolved institutional decisions without owner evidence.
- This spec does not authorize direct changes to `main`, production deployment or institutional acceptance.

## User Stories

- As a release owner, I want a deterministic gate report before publishing a candidate.
- As an institutional stakeholder, I want unresolved decisions visible rather than silently treated as approved.

## Scope

Execute technical and academic validation gates, traceability closure, accessibility/security/observability/backup/rollback evidence, release package, approval and explicit deferred decisions.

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
- Use a release gate at the highest existing seams: full tests, contract checks, security/accessibility, reproducibility, backup/restore, controlled migration rehearsal and evidence review; keep release approval separate from technical completion.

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

- M8 is the preceding parent milestone.
- Relevant ADRs, requirement documents, source artifacts and Project metadata must remain available and digest-verified.

## Rollback

- For incompatible contract changes, take and verify a backup, declare the controlled downtime window, execute one cutover, validate post-cutover, and restore the verified backup if any gate fails. Local development changes must be revertible without data loss.

## Implementation Decisions

- Use a release gate at the highest existing seams: full tests, contract checks, security/accessibility, reproducibility, backup/restore, controlled migration rehearsal and evidence review; keep release approval separate from technical completion.
- Reuse existing repository seams before introducing a new abstraction; any new seam requires an ADR or explicit design evidence.

## Acceptance Criteria

- [ ] All requirements map to source, implementation/design evidence, tests and residual risks.
- [ ] SC-01 through SC-14 pass for each published parent spec and validation notes are retained.
- [ ] The release rehearsal records backup, downtime, migration, post-checks and restoration rollback.
- [ ] The release package distinguishes verified local/academic evidence from institutional approval.
- [ ] A release decision names owner, evidence status, open blockers and rollback authority.

## Validation Notes

- SC-01 through SC-08 were applied independently to every acceptance criterion: independently verifiable, atomic, observable, bounded, traceable, unambiguous, non-placeholder and vocabulary-consistent.
- SC-09 through SC-14 pass for goal/non-goal coverage, explicit test seam, justified decisions, owned risks, ticket readiness and repository vocabulary.
- Source provenance is captured in the paired RequirementsArtifact JSON; PDF sources are design evidence only.
- Open institutional decisions remain visible and block institutional release claims, not publication of this parent spec.
- Publication approval: explicit user approval for exactly 10 specs, Project/milestones/labels configuration, and no tickets.
