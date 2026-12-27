# ADR-009: Web platform first-release boundary

- Status: Accepted
- Date: 2026-12-23
- Owner: Project maintainer
- Scope: Product and UX boundary for the first complete DeepPharma web-platform release
- Verification: Review against `CONTEXT.md`, the approved requirements, and the first-release acceptance criteria; run the repository documentation and product gates before implementation handoff.

## Context

DeepPharma currently provides a local MVP with a functional inventory and alert
screen. The project needs a complete web-platform shape without expanding into
clinical decision support, procurement automation, or unapproved external
integrations.

## Decision

The first web-platform release will serve operational users in health centres
and regional or pharmacy supervisors. It will include:

- a public landing page explaining the product, audience, capabilities,
  limitations, security posture, documentation and contact/demo actions;
- JWT-backed login, logout, protected routes and scope-aware authorization;
- an authenticated application shell;
- an operational dashboard focused on pending work rather than vanity metrics;
- inventory consultation;
- risk-signal and alert list/detail journeys;
- alert acknowledgement, review, resolution and dismissal;
- auditable alert history;
- responsive desktop-first behavior with a WCAG 2.2 AA design target.

The first release will use three web roles:

- `Operational User`;
- `Supervisor / Pharmacy Manager`;
- `System Administrator`.

Users will only access authorized health-centre or regional scopes. Access is
denied by default.

The first release will use synthetic, public or explicitly authorized data,
manual inventory inputs, controlled local datasets and the deterministic
operational baseline. Real external source-system connections, external
notifications, organization-managed SSO, MFA, model-engineer workflows,
SUS-evaluation workflows and
production claims are deferred.

## Operational semantics

The primary user outcome is to identify which medicines require attention, at
which centre and why, then record an auditable action.

Risk is always presented as an operational signal. `INDETERMINATE` is not
presented as low risk or `OK`. The UI exposes the signal level, origin, version,
generation date, horizon, input data and limitations.

Alert transitions are:

```text
NUEVA -> RECONOCIDA -> EN_REVISION -> RESUELTA
NUEVA / RECONOCIDA / EN_REVISION -> DESCARTADA
```

Resolution and dismissal require an observation. Every transition records the
actor, timestamp, scope, previous state, new state and trace/correlation ID.

## Consequences

- The first implementation can be delivered as a coherent vertical slice:
  landing, login, dashboard, inventory, alert review and audit history.
- Dataset management, reports, administration depth and external integrations
  remain later slices rather than being implied by the first release.
- Product copy must avoid clinical claims and must expose system limitations.
- Accessibility, authorization and auditability are release requirements, not
  optional polish.
- Staging is the first hosted target; it must use authorized or synthetic data,
  external secrets, reproducible migrations, health checks and recovery
  documentation.

## Alternatives considered

- **Build every module at once:** rejected because it increases scope without
  validating the primary operational journey.
- **Treat the dashboard as an analytics-only home page:** rejected because the
  product's primary value is triaging operational work.
- **Connect real external systems in the first release:** rejected until
  data contracts, authorization, privacy, operational ownership and external
  approval exist.
- **Expand into clinical recommendations:** rejected because it violates the
  product boundary.

## Verification

Verify the first release against the approved vertical-slice acceptance
criteria, role/scope authorization tests, accessibility checks, alert lifecycle
tests, audit-history tests, and staging operational checks.
