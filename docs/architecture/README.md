# Technical architecture

- Status: Current informative architecture
- Date: 2026-12-10
- Owner: Project maintainer
- Scope: Open Source application design at the current repository fixed point
- Verification: `npm run docs:check`; API tests and the architecture fixture validator

DeepPharma is a modular monolith for medicine inventory and operational
stockout-risk signals. The current implementation keeps the API, persistence,
validation, deterministic risk evaluation, alert lifecycle, local job execution,
and web client in one repository. It does not claim clinical decision support,
real external-source delivery, or production deployment.

## Architecture map

| Topic                          | Document                                                                    | Evidence                                                                             |
| ------------------------------ | --------------------------------------------------------------------------- | ------------------------------------------------------------------------------------ |
| System shape and boundaries    | [System overview](system-overview.md)                                       | [`system-overview.puml`](views/system-overview.puml)                                 |
| Stored entities and invariants | [Data model](data-model.md)                                                 | [`data-model.puml`](views/data-model.puml); SQLAlchemy models and Alembic migrations |
| Jobs and local execution       | [Execution plane](execution.md)                                             | [`execution.puml`](views/execution.puml); `layered-execution-plane.json`             |
| First web-platform frontend    | [Web platform frontend architecture](web-platform-frontend-architecture.md) | Route, module, interaction, accessibility and test handoff                           |
| Web feature boundaries         | [Web feature boundaries](web-feature-boundaries.md)                         | Ticket #137 component interfaces and residual coupling                               |
| Inventory cross-context port   | [Inventory cross-context port](inventory-cross-context-port.md)             | `app/domain/inventory/ports.py`; port contract tests                                 |
| Agents service boundary        | [Agents service](agents-service.md)                                         | Ticket #151 service health/readiness, uv workspace, and OpenAPI drift artifact       |
| Shared Python API client       | [Shared Python API client](py-core-client.md)                               | Ticket #152 typed transport, auth, retry, trace/correlation propagation              |
| Agents observability           | [Agents observability](agents-observability.md)                             | Ticket #153 correlated IDs, structured events, and OpenTelemetry spans               |
| Risk triage agent              | [Risk triage agent](risk-triage-agent.md)                                   | Ticket #155 read-only graph, typed state, API route, and integration evidence        |
| Release-notes agent            | [Release-notes agent](release-notes-agent.md)                               | Ticket #156 typed draft graph, sole text tool, and review-needed safety boundary     |
| Model cards                    | [Model cards](model-cards.md)                                               | Ticket #172 format and `baseline-rules-1` non-clinical fallback card                 |
| Threat model                   | [Threat model](threat-model.md)                                             | Ticket #168 authentication, data, trust-boundary, and residual-risk record           |
| Release workflow               | [Release workflow](release-workflow.md)                                     | Ticket #166 GHCR publication, provenance, version identity, and #156 review boundary |

## Accepted decisions applied here

- [ADR-002](../decisions/ADR-002-product-boundary.md) limits the product to
  operational inventory and risk signals.
- [ADR-003](../decisions/ADR-003-data-policy.md) requires synthetic, public, or
  explicitly authorized data with declared provenance.
- [ADR-004](../decisions/ADR-004-modular-architecture.md) selects a modular
  monolith with explicit domain, application, persistence, adapter, API, and web
  boundaries.
- [ADR-005](../decisions/ADR-005-api-versioning.md) makes `/api/v1` the public
  HTTP compatibility boundary.
- [ADR-006](../decisions/ADR-006-authorization.md) requires deny-by-default,
  role-and-scope authorization and auditability.
- [ADR-007](../decisions/ADR-007-testing.md) defines unit, integration, negative,
  contract, and documentation evidence at the relevant seams.
- [ADR-008](../decisions/ADR-008-operations.md) limits operational claims to the
  documented local setup and simulated seams.
- [ADR-009](../decisions/ADR-009-web-platform-first-release.md) defines the
  first web-platform release boundary.
- [ADR-010](ADR-010-inventory-cross-context-port.md) defines the transactional
  inventory port for cross-context dataset and risk/alert consumers.

The architecture is informative; accepted decisions and contracts remain
normative. When this page conflicts with implementation or accepted decisions,
update the architecture description or treat the implementation as defective
according to [ADR-001](../decisions/ADR-001-documentation-authority.md).
