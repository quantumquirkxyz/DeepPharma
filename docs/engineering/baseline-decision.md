# Software Engineering Baseline Decision

**Date:** 2026-11-25
**Status:** Draft for grill-with-docs; not approved
**Authority:** project owner and recorded academic documentation

## Decision

This document proposes a technical baseline for discussion. It does not claim
that institutional data, ML results, real SALMI integration, or SUS evidence
exist.

## Closed Technical Decisions

- RUP and UML 2.5.1 for the academic package.
- SDD for the spec, plan, tasks, and verification.
- Layered modular monolith for the MVP.
- FastAPI/SQLAlchemy/Alembic for the API and persistence.
- Next.js/TypeScript for the frontend.
- Alembic as the sole schema authority.
- Non-negative integer stock in units for the MVP.
- Validation before applying data.
- Immutable datasets by version.
- Reproducible ML pipeline using authorized synthetic/public data.
- ML target variable based on simulated future risk, not on the fallback
  threshold.
- Explicit, deterministic, and auditable ML fallback when the model is
  unavailable.
- Complete lineage for every risk result, with no silent recalculation of
  historical results.
- ML monitoring of quality, distribution, and drift using synthetic fixtures
  with controlled change.
- Full reproducibility of ML experiments through code, dependencies, seed,
  configuration, data, and environment.
- Operational explainability with explicit limitations, without claiming
  causality or clinical justification.
- Mandatory human review for any action following a risk result or alert.
- Append-only audit of domain events and human decisions with verifiable
  integrity.
- Audit access restricted by role and scope.
- Complete source dataset restricted, with a minimal operational projection.
- Protection of originals through encryption, least privilege, auditing, and
  credential rotation.
- Documented response to data incidents, including containment and
  preservation of evidence.
- Auditable kill switch and rollback for the model, notifications, and
  integrations.
- Separate priority and risk taxonomies for work items.
- Parent Spec/Sub-Spec/Ticket chain unified under `area:requirements`.
- Parent Spec → Sub-Spec → Ticket relationships represented through mandatory
  native sub-issues.
- Milestones used as deliverables, not as phases or substitutes for hierarchy.
- Labels as shared metadata across Issues, PRs, and Project, with documented
  Status synchronization.
- Status/labels synchronization through verifiable automation, not assumed to
  be provided by GraphQL.
- `status:needs-info` separate from `area:requirements`, with
  cross-cutting `status:blocked`.
- Hierarchical readiness from Parent Spec to executable Ticket.
- Layered specification: approved Parent Spec, then approved Sub-Spec, then
  Tickets through `to-tickets`.
- Remote order: Project, Milestones, Parent Specs, Sub-Specs, and finally
  Tickets.
- Target Project `DeepPharma — MVP` on `quantumquirkxyz/DeepPharma`;
  private initially, with remote creation pending.
- Initial partition into five Milestones: baseline/governance, data/inventory,
  ML risk/fallback, alerts/audit/notifications, and
  security/operations/verification.
- Uniform label contract for Parent Specs, Sub-Specs, Tickets, and PRs.
- Explicit native `blocked_by` dependencies kept separate from the hierarchy.
- Controlled traceability Ticket → branch `issue/<number>-<slug>` → PR.
- Tracker and PRs in English; existing academic and technical documentation may
  remain in Spanish.
- Labels as the canonical source of types, with native Issue Types only if they
  are compatible without semantic duplication.

The consolidated tracker design is in
`docs/engineering/tracker-design.md`.
- Versioned deterministic baseline `baseline-rules-1` as fallback and
  reference.
- ML lifecycle with `ENTRENADO`, `EVALUADO`, `APROBADO`, and `RETIRADO` states.
- Alerts separate from predictions.
- RBAC separate from center scope.
- SALMI behind a port and adapter.
- Jobs as a seam for future heavy processing.
- Executed evidence separate from designed cases.
- Unit, integration, system, and acceptance tests with traceability.
- Reproducible local deployment through Docker/Compose.
- Production observability designed, with verifiable backup/restore recovery.
- Notifications through a simulated, idempotent adapter.
- Temporary retention of synthetic fixtures during development/evaluation, with
  documented deletion; institutional retention pending.
- Performance defined as a reproducible benchmark; numeric SLOs pending a
  representative environment and measurement.
- SUS defined as a separate academic evaluation, subject to a protocol and
  execution evidence.

## Pending External Decisions

- institutional permissions by center;
- source and license for historical data;
- institutional definition of stockout;
- consumption and days-of-coverage formula;
- SUS protocol, sample, and result;
- SALMI contract;
- institutional data retention;
- measured performance objectives.

These decisions remain in `docs/requirements/clarifications.md`.

## Closure Criterion

The documentation refinement will be closed through
`docs/engineering/baseline-closure-checklist.md`.
The closure requires documentation consistency and does not allow unexecuted
tests or pending external decisions to be converted into evidence or approval.
