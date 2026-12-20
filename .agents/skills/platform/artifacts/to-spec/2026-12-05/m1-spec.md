# M1 Setup and Governance

**Spec metadata**

- Milestone: M1 Setup y gobernanza
- Type: Epic; initiative: Gobernanza; area: Skills
- Owner: quantumquirkxyz
- Priority: P1 High; risk: R1 High; effort: M
- Requirement IDs: RNF-20, RNF-18, RNF-19
- Use cases: CU-18, CU-19
- ADRs: ADR-020, ADR-030, ADR-042, ADR-049, ADR-050, ADR-051, ADR-061
- Project: #32
- Next consumer: `to-tickets` (after approval; no tickets are created by this publication)

## Goals

- Make governance, ownership, tracker metadata, canonical Skills provenance and Project workflow explicit and enforceable.
- Preserve an auditable handoff from requirements to architecture, implementation and validation.

## Non-goals

- No implementation tickets, automated production workflow, real identity provider, institutional RBAC approval, or deployment.
- This spec does not authorize direct changes to `main`, production deployment or institutional acceptance.

## User Stories

- As a maintainer, I want one owner and complete metadata per work item.
- As a reviewer, I want Project status and issue labels to be reconcilable.

## Scope

Configure Project #32 fields/views already defined by the contract, milestone mapping, labels, status synchronization expectations, ownership, evidence state, and canonical/compatibility skill provenance.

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
- Use GitHub Issues as the durable work-item seam and Project V2 as the planning view; labels remain issue-owned source metadata; Project fields mirror the contract only after issue membership; canonical Skills remain authoritative and compatibility symlinks are generated.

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

- M0 is the preceding parent milestone.
- Relevant ADRs, requirement documents, source artifacts and Project metadata must remain available and digest-verified.

## Rollback

- For incompatible contract changes, take and verify a backup, declare the controlled downtime window, execute one cutover, validate post-cutover, and restore the verified backup if any gate fails. Local development changes must be revertible without data loss.

## Implementation Decisions

- Use GitHub Issues as the durable work-item seam and Project V2 as the planning view; labels remain issue-owned source metadata; Project fields mirror the contract only after issue membership; canonical Skills remain authoritative and compatibility symlinks are generated.
- Reuse existing repository seams before introducing a new abstraction; any new seam requires an ADR or explicit design evidence.

## Acceptance Criteria

- [ ] Project #32 contains the required planning fields and milestone options.
- [ ] Each spec issue has `spec`, `ready-for-agent`, type, area, priority, risk and evidence labels.
- [ ] Ownership, milestone, Project membership and field mappings are recorded in the artifact.
- [ ] Canonical Skills and compatibility-view provenance are explicitly checked.
- [ ] Governance validation rejects missing owner, source, acceptance criteria or evidence.

## Validation Notes

- SC-01 through SC-08 were applied independently to every acceptance criterion: independently verifiable, atomic, observable, bounded, traceable, unambiguous, non-placeholder and vocabulary-consistent.
- SC-09 through SC-14 pass for goal/non-goal coverage, explicit test seam, justified decisions, owned risks, ticket readiness and repository vocabulary.
- Source provenance is captured in the paired RequirementsArtifact JSON; PDF sources are design evidence only.
- Open institutional decisions remain visible and block institutional release claims, not publication of this parent spec.
- Publication approval: explicit user approval for exactly 10 specs, Project/milestones/labels configuration, and no tickets.
