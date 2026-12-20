# DeepPharma Context

## Product

DeepPharma is an open source application for medicine inventory and operational
stockout-risk signals. It helps authorized users review inventory, validate data,
evaluate risk, and manage auditable alerts.

DeepPharma is not a clinical decision system. It does not diagnose, recommend
treatment, decide purchases, or claim to be a source of clinical truth.

## Current boundary

The product includes:

- medicine and health-center catalogs;
- current inventory and append-only inventory history;
- dataset validation and import;
- reproducible local risk evaluation;
- an explicitly labelled deterministic baseline;
- alert lifecycle management;
- role and health-center authorization;
- auditability, idempotency, readiness, and local operational tooling.

The product excludes clinical decisions, unauthorized private data, real SALMI
or notification integrations, production availability claims, and institutional
approval. Local fixtures use synthetic, public, or explicitly authorized data
and must declare their provenance.

## Current implementation shape

DeepPharma is a modular monolith:

- `apps/api/` is a FastAPI application using SQLAlchemy and Alembic.
- `apps/web/` is a Next.js client.
- SQLite is the default local database; PostgreSQL-compatible configuration is
  supported and must be verified separately.
- API routes are versioned under `/api/v1`.
- Database migrations, not startup code, own schema changes.
- Local jobs and simulated adapters are development seams, not distributed
  production services.

The implementation is a local MVP baseline. Passing local checks does not prove
clinical validity, production readiness, external security assurance, or
institutional compatibility.

## Domain vocabulary

- **Inventory:** the current known stock for a medicine at a health center.
- **Inventory history:** append-only records of stock changes, actor, source,
  version, trace, and integrity metadata.
- **Risk signal:** an operational result with a level, origin, horizon, and
  limitations. It is not a clinical prediction.
- **Alert:** an auditable operational condition derived from a risk signal.
- **Indeterminate:** insufficient data for a reliable operational calculation;
  it must not be presented as low risk or as `OK`.
- **Stale inventory:** data whose currency is not sufficient to present it as
  current.
- **Deterministic baseline:** a versioned operational fallback, never an
  approved clinical model.

## Documentation authority

The active documentation is intentionally small:

1. `CONTEXT.md` defines product identity, vocabulary, scope, and limits.
2. `docs/decisions/` records accepted, difficult-to-reverse decisions.
3. `docs/reference/` defines stable consumer contracts and configuration.
4. `docs/operations/` defines local operation, recovery, and incidents.
5. `docs/quality/` records executable checks and their evidence boundaries.

The root `README.md` is the contributor entry point and `docs/README.md` is the
documentation index. When code contradicts accepted documentation, treat the
contradiction as a defect; change the normative document first only when the
documented decision is wrong.

## Documentation rules

Persisted documentation is written in English and serves open source
contributors. A document remains active only when it helps someone understand,
execute, verify, or operate DeepPharma. Duplicate, academic, historical, draft,
or unconsumed material is removed from the active tree rather than preserved as
a public archive.

Accepted normative documents declare an owner, status, scope, date, and
verification method. Documentation changes are reviewed and must pass
`npm run docs:check`.

## Local reference material

Third-party books under `docs/_local-books/` are local-only, ignored by Git, and
not project documentation. Decisions are expressed in DeepPharma's own words.
