# Architecture Reference

- **Status:** Accepted
- **Owner:** Project maintainer
- **Scope:** Current DeepPharma runtime shape
- **Verification:** API, web, migration, and documentation checks

## Shape

DeepPharma is a modular monolith. The API is a FastAPI application using
SQLAlchemy and Alembic. The web client is a Next.js application. API resources
are versioned under `/api/v1`. The repository now has a root uv workspace whose
current Python member is `apps/api`; this is Phase 1 scaffolding only and does
not move business logic or change runtime ownership. The root `package.json`
also declares the Bun workspace with `apps/web` as its current JavaScript
member.

## Boundaries

- Catalog, inventory, datasets, risk, alerts, and jobs remain separate modules.
- Database migrations own schema changes; startup does not create tables.
- Inventory writes use optimistic versions and append-only history.
- Risk evaluation persists provenance, limitations, and idempotency claims.
- Local jobs and simulated adapters are development seams, not distributed
  delivery guarantees.
- The root `pyproject.toml` owns workspace membership and the root `uv.lock`;
  `apps/api/pyproject.toml` and its existing lockfile remain available as
  compatibility shims until later migration Tickets land.
- The root `package.json` owns Bun workspace membership and delegates web
  checks to `apps/web`; the existing web package and lockfile remain the
  compatibility runtime boundary.
- `turbo.json` coordinates the Bun web package tasks with explicit root tasks
  that invoke uv-managed API commands; the API is not silently omitted from
  combined checks merely because it is not a JavaScript workspace package.
- `.pre-commit-config.yaml` invokes the same API Ruff/mypy and web ESLint
  commands locally, adds Prettier for changed text files, and scans staged
  content with gitleaks; failed hooks remain blocking.
- Authentication is layered under `apps/api/app/domain/auth`,
  `application/auth`, and `infrastructure/auth`; `api/routers/auth.py` is the
  thin HTTP boundary. `app/auth.py` remains a compatibility export for
  existing non-auth routers until their own layering Tickets land.
- Catalog is layered under `apps/api/app/domain/catalog`,
  `application/catalog`, and `infrastructure/catalog`; `api/routers/catalog.py`
  is the thin HTTP boundary. `app/catalog.py` remains a compatibility router
  export while later bounded contexts are migrated.
- Inventory is layered under `apps/api/app/domain/inventory`,
  `application/inventory`, and `infrastructure/inventory`;
  `api/routers/inventory.py` is the thin HTTP boundary. `app/inventory.py`
  remains a compatibility router export while downstream contexts are migrated.
- SQLite supports local development. PostgreSQL-compatible configuration is
  supported by the API but is not validated by an integration service in this
  repository; production availability is not claimed.

## Idempotency concurrency evidence

Risk evaluation claims are inserted inside a SQLAlchemy savepoint and replayed
from the committed claim after a uniqueness race. The API test suite exercises
this behavior with concurrent SQLite sessions, exercising the transaction path
on SQLite. PostgreSQL behavior remains unverified because this repository has
no PostgreSQL integration fixture.

## Data flow

```text
Web client -> versioned API -> authorization -> domain module
           -> SQLAlchemy/Alembic -> SQLite or PostgreSQL
```

## Evolution rule

Prefer deep module boundaries and explicit contracts before adding services,
cloud dependencies, or external integrations. A new boundary requires an ADR,
an owner, a migration path, and executable verification.
