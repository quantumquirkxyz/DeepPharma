# DeepPharma Context

## Product identity

DeepPharma is an Open Source project for managing medicine inventory and
evaluating operational stockout-risk signals. It supports reproducible
evaluations, explainable rules, and auditable alerts for authorized users.

The product is not a clinical decision system. Its outputs are operational
signals, not diagnoses, treatment recommendations, or therapeutic decisions.

## Product boundary

The current boundary includes:

- medicine and inventory records;
- dataset validation and import;
- reproducible operational-risk evaluation;
- deterministic fallback rules;
- alert lifecycle management;
- scoped authorization and auditability;
- local development and simulated external-source seams.

The current boundary excludes clinical decisions, unauthorized private data,
real external integrations, and production deployment claims.

Only synthetic, public, or explicitly authorized data may be used. Fixtures must
be labelled according to their data source.

## Repository identity

- **Repository:** DeepPharma
- **Audience:** Open Source developers and contributors
- **Normative language:** English
- **License:** see `LICENSE`
- **Canonical skills:** `.agents/skills/`
- **Compatibility view:** `.claude/skills/` (generated; do not edit by hand)
- **Skill provenance:** `skills-lock.json`

## Documentation authority

The maintained documentation is the current source of truth:

1. `CONTEXT.md` defines identity, scope, and product limits.
2. `docs/decisions/` contains accepted technical decisions.
3. Accepted contracts, requirements, security policies, and operations policies
   define expected behavior within their areas.
4. Tutorials, guides, explanations, reports, and drafts are informative.

When implementation contradicts accepted documentation, treat the contradiction
as an implementation defect. Change the normative document first when the
documented behavior is wrong.

## Documentation lifecycle

Documents use these states:

- `Draft`
- `Proposed`
- `Accepted`
- `Deprecated`
- `Superseded`
- `Rejected`

Only `Accepted` documents are normative. Deprecated, superseded, and rejected
decisions are not retained as a public historical archive.

Every normative document declares an owner, status, date, scope, and verification
method. Documentation changes are made through Pull Requests and must pass the
documentation validation gate.

## Documentation architecture

The documentation follows Diataxis:

- `docs/tutorials/` teaches a complete first outcome.
- `docs/guides/` explains how to perform a specific task.
- `docs/reference/` defines stable contracts and configuration.
- `docs/explanation/` explains concepts and trade-offs.
- `docs/architecture/` describes the current technical design.
- `docs/decisions/` contains new accepted ADRs.
- `docs/operations/` covers deployment, recovery, and incidents.
- `docs/quality/` covers verification and release evidence.

The migration inventory is maintained in
[`docs/documentation-migration-inventory.md`](docs/documentation-migration-inventory.md).

## Engineering baseline

The implementation uses a FastAPI/SQLAlchemy/Alembic API and a Next.js web
application, with SQLite for local development and PostgreSQL-compatible
configuration. Engineering decisions must be documented in English and verified
by executable checks where practical.

## Local reference material

Third-party software-engineering books may be kept locally under
`docs/_local-books/`. They are ignored by Git, are not project documentation,
and have no normative authority. Project decisions must be expressed in the
project's own words.
