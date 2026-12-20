# Architecture Reference

- **Status:** Accepted
- **Owner:** Project maintainer
- **Scope:** Current DeepPharma runtime shape
- **Verification:** API, web, migration, and documentation checks

## Shape

DeepPharma is a modular monolith. The API is a FastAPI application using
SQLAlchemy and Alembic. The web client is a Next.js application. API resources
are versioned under `/api/v1`.

## Boundaries

- Catalog, inventory, datasets, risk, alerts, and jobs remain separate modules.
- Database migrations own schema changes; startup does not create tables.
- Inventory writes use optimistic versions and append-only history.
- Risk evaluation persists provenance, limitations, and idempotency claims.
- Local jobs and simulated adapters are development seams, not distributed
  delivery guarantees.
- SQLite supports local development. PostgreSQL validation runs use Kiri with a
  disposable database; production availability is not claimed.

## Data flow

```text
Web client -> versioned API -> authorization -> domain module
           -> SQLAlchemy/Alembic -> SQLite or PostgreSQL
```

## Evolution rule

Prefer deep module boundaries and explicit contracts before adding services,
cloud dependencies, or external integrations. A new boundary requires an ADR,
an owner, a migration path, and executable verification.
