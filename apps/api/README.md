# DeepPharma API

## Run

```bash
uv run fastapi dev app/main.py
```

Apply schema and load synthetic data:

```bash
uv run alembic upgrade head
uv run python -m scripts.seed
```

The tracer bullet uses SQLite by default for local development. Set
`DATABASE_URL` to a PostgreSQL SQLAlchemy URL for the target environment.
Set `SECRET_KEY` to a securely generated value before starting the API.
Local jobs use `JOB_DATABASE_PATH` when set. Relative values are resolved from
`apps/api` (not the process working directory), parent directories are created
automatically, and `:memory:` remains available for tests.

## Current endpoints

- `GET /health`
- `GET /api/v1/inventory`
- `POST /api/v1/inventory`
- `GET /api/v1/inventory/{inventory_id}/history`
- `GET /api/v1/catalog/medicamentos`
- `GET /api/v1/catalog/centros-salud`
- `POST /api/v1/risk/evaluate`
- `GET /api/v1/predictions`
- `GET /api/v1/alerts`
- `PATCH /api/v1/alerts/{alert_id}`
- `GET /api/v1/alerts/{alert_id}/history`
- `GET /api/v1/datasets`
- `POST /api/v1/datasets`
- `POST /api/v1/datasets/validate` (alias operativo)

Risk evaluation currently uses the documented deterministic baseline
`baseline-rules-1`: stock `<= 10` is critical, `11–30` is medium, and
values above `30` are low. It is not an ML model and has no claimed accuracy.
Alert transitions are audited with actor, previous state, new state and optional
comment.

All data routes require bearer authentication and enforce assigned health-center scope; responses and errors carry `traceId`. Alert transitions persist append-only `RevisionAlerta` records with integrity hashes, and simulated critical notifications are idempotent without external delivery. OpenAPI formalization, institutional validation, production deployment, real SALMI integration and external notification delivery remain pending.


## Runtime contracts

- `centro_salud_id`, `medicamento_id` and `stock_actual` accept JSON integers only: booleans, floats (including integral floats), `NaN`/`Infinity`, and strings are rejected. Dataset reads project `datos` to the authenticated user's assigned centers; mixed-center datasets never expose out-of-scope rows.
- Inventory history stores the request trace ID, generating one when the client omits it. Notification idempotency is based on alert, event and contract version (or an explicit correlation ID), never on `traceId`.
- `RegistroInventario` and `RevisionAlerta` are global append-only chains ordered by `id`; hashes include the row `id`, timestamp, business fields, actor/context and predecessor. SQLite uses ORM hooks plus explicit verification. Migration `010_append_only_postgres` adds PostgreSQL `BEFORE INSERT`/`UPDATE`/`DELETE` triggers, `pg_advisory_xact_lock` serialization, `pgcrypto` hashing and public UPDATE/DELETE revocation. PostgreSQL execution was **NOT RUN** in the local evidence; the SQL migration is covered by static-definition tests only.
- `Idempotency-Key` stores a stable payload fingerprint plus authenticated user, authorized-center scope and operation. A key replay returns the original validation errors; a different payload, user, scope or operation returns `409`.
- Mutating an existing inventory row requires `expected_version`; missing or stale versions return `422`/`409`. Dataset rows that update an existing inventory row must also include `expected_version`; new rows do not need one.
- Alembic is the schema authority. Startup does not create tables; run `uv run alembic upgrade head` before the API or seed script.
