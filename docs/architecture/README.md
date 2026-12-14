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

| Topic | Document | Evidence |
|---|---|---|
| System shape and boundaries | [System overview](system-overview.md) | [`system-overview.puml`](views/system-overview.puml) |
| Stored entities and invariants | [Data model](data-model.md) | [`data-model.puml`](views/data-model.puml); SQLAlchemy models and Alembic migrations |
| Jobs and local execution | [Execution plane](execution.md) | [`execution.puml`](views/execution.puml); `layered-execution-plane.json` |

## Accepted decisions applied here

- [DEC-002](../decisions/DEC-002-product-boundary.md) limits the product to
  operational inventory and risk signals.
- [DEC-003](../decisions/DEC-003-data-policy.md) requires synthetic, public, or
  explicitly authorized data with declared provenance.
- [DEC-004](../decisions/DEC-004-modular-architecture.md) selects a modular
  monolith with explicit domain, application, persistence, adapter, API, and web
  boundaries.
- [DEC-005](../decisions/DEC-005-api-versioning.md) makes `/api/v1` the public
  HTTP compatibility boundary.
- [DEC-006](../decisions/DEC-006-authorization.md) requires deny-by-default,
  role-and-scope authorization and auditability.
- [DEC-007](../decisions/DEC-007-testing.md) defines unit, integration, negative,
  contract, and documentation evidence at the relevant seams.
- [DEC-008](../decisions/DEC-008-operations.md) limits operational claims to the
  documented local setup and simulated seams.

The architecture is informative; accepted decisions and contracts remain
normative. When this page conflicts with implementation or accepted decisions,
update the architecture description or treat the implementation as defective
according to [DEC-001](../decisions/DEC-001-documentation-authority.md).
