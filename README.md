# DeepPharma

<img alt="Version" src="https://img.shields.io/badge/version-4.1.0-facc15?style=flat-square&labelColor=0f172a" />

Academic and experimental software for medicine inventory management and
operational stockout-risk exploration. DeepPharma is **not** a clinical
decision system, does not claim institutional truth, and does not provide a
production SALMI integration.

**Versioning:** Quirk Skills bundle version: `4.1.0`.

> **Current status:** the latest local implementation wave is present and
> verified. This is not a production, clinical or institutional release.

## What exists today

### Executable tracer bullet

- FastAPI API with SQLite local development and PostgreSQL-compatible
  configuration.
- JWT authentication with role-derived scopes.
- Medicine and health-center catalogs.
- Inventory read/update flow with inventory history.
- Dataset validation with row-level errors and immutable validation records.
- Reproducible local ML pipeline with temporal validation, digests, metrics and operational explanations.
- Local model registry/drift services with migration `012`, lifecycle audit events and kill-switch semantics.
- Durable local worker queue with leases, retries, idempotency and cancellation.
- Structured redacted observability, correlation/trace IDs and `GET /ready`.
- Reports/exports, dataset workspace and administrative users/roles panels.
- Deterministic operational-risk baseline (`baseline-rules-1`).
- Basic alert creation, acknowledgement and history.
- Next.js promotion dashboard with an explicit API-unavailable demo fallback.
- Synchronous LangGraph promotion workflow with durable runs, human review,
  explicit deterministic fallback and rollback endpoint.
- Alembic migration chain through the current local schema.

### Explicitly not complete

The following capabilities remain pending for production, institutional or
complete-MVP assurance; local implementation evidence is listed above:

- 30-day consumption-based coverage and `INDETERMINATE` handling.
- Real model serving, external registry publication and canary health evaluation.
- Production drift alerting, collector/dashboard ownership and operational SLOs.
- Restricted audit queries with integrity verification.
- Simulated notifications with idempotent retry.
- Health-center scope enforcement, retention, incident controls and kill switch.
- Institutional data governance, external security assessment and full release verification against AC-01–AC-14.

A promotion workflow is documented as a future design only; it is not implemented
in this baseline slice. Its proposed API contract, states, traceability, fallback,
rollback and known UI gap are documented in
[`docs/architecture/promotion-platform.md`](docs/architecture/promotion-platform.md).

Synthetic, public, or explicitly authorised data only. No institutional data or
credentials belong in this repository.

## Architecture

The current implementation is a small modular monolith. The domain seams are
intentionally narrow so each MVP ticket can be implemented and verified
independently.

```mermaid
flowchart LR
    Browser["Next.js web app"] -->|HTTP JSON + bearer token| API["FastAPI API"]
    API --> Auth["JWT auth and scopes"]
    API --> Catalog["Catalog routes"]
    API --> Inventory["Inventory routes"]
    API --> Datasets["Dataset validation"]
    API --> Risk["Risk baseline and alerts"]
    Auth --> DB[("SQLAlchemy database")]
    Catalog --> DB
    Inventory --> DB
    Datasets --> DB
    Risk --> DB
    DB --> Migrations["Alembic migrations"]
```

### Runtime request flow

```mermaid
sequenceDiagram
    actor User as Pharmacist
    participant Web as Next.js
    participant API as FastAPI
    participant Auth as JWT scope guard
    participant DB as Database

    User->>Web: Sign in
    Web->>API: POST /token
    API->>DB: Load active user
    API-->>Web: Bearer token
    Web->>API: GET /api/v1/inventory
    API->>Auth: Validate token and scope
    Auth->>DB: Read inventory
    DB-->>API: Inventory records
    API-->>Web: JSON response
    User->>Web: Register stock update
    Web->>API: POST /api/v1/inventory
    API->>Auth: Validate inventory:write
    API->>DB: Update inventory and append history
    API-->>Web: Updated inventory
```

### Delivery hierarchy

```mermaid
flowchart TD
    Milestone["Milestone"] --> Parent["Parent Spec"]
    Parent --> SubSpec["Sub-Spec"]
    SubSpec --> Ticket["Ticket"]
    Ticket --> Branch["issue/<number>-<slug>"]
    Branch --> PR["Pull Request"]
    PR --> Evidence["Tests and evidence"]
```

The public GitHub Project is the delivery index:

- [DeepPharma — MVP Project](https://github.com/users/quantumquirkxyz/projects/31)
- [Repository](https://github.com/quantumquirkxyz/DeepPharma)
- 5 milestones, 5 Parent Specs, 18 Sub-Specs and 18 Tickets.
- All work items are assigned to `quantumquirkxyz`.
- Current implementation frontier: Tickets [#25](https://github.com/quantumquirkxyz/DeepPharma/issues/25)
  and [#28](https://github.com/quantumquirkxyz/DeepPharma/issues/28).

## Local development

### Prerequisites

- Python 3.12+
- [`uv`](https://docs.astral.sh/uv/)
- Node.js compatible with the installed Bun release
- [`bun`](https://bun.sh/)

### Start the API

Use a fresh local SQLite file so an older local database cannot mask migration
problems:

```bash
cd apps/api
uv sync
export DATABASE_URL='sqlite:///./deeppharma-local.db'
export SECRET_KEY='replace-with-a-local-secret-of-at-least-32-bytes'
uv run alembic upgrade head
DEMO_PASSWORD='local-only-password' uv run python -m scripts.seed
uv run fastapi dev app/main.py
```

The API is available at `http://127.0.0.1:8000`. OpenAPI documentation is
available at `/docs`.

### Start the web app

In another terminal:

```bash
cd apps/web
bun install
NEXT_PUBLIC_API_URL='http://127.0.0.1:8000' bun run dev
```

The web app is available at `http://127.0.0.1:3000`.

## API surface

The local API also exposes `GET /ready` for dependency readiness, reports/export routes under `/api/v1/reports`, dataset routes under `/api/v1/datasets` and admin read routes under `/api/v1/admin`. Registry/drift services and the worker queue are local service seams, not external production integrations.

| Area | Endpoint | Purpose |
|---|---|---|
| System | `GET /health` | Service liveness |
| System | `GET /ready` | Database-backed service readiness |
| Auth | `POST /token` | Obtain a scoped bearer token |
| Catalog | `GET /api/v1/catalog/medicamentos` | List medicines |
| Catalog | `GET /api/v1/catalog/centros-salud` | List health centers |
| Inventory | `GET/POST /api/v1/inventory` | Read or update current stock |
| Inventory | `GET /api/v1/inventory/{id}/history` | Read inventory history |
| Datasets | `POST /api/v1/datasets/validate` | Validate and persist dataset intake |
| Risk | `POST /api/v1/risk/evaluate` | Evaluate the deterministic baseline |
| Risk | `GET /api/v1/predictions` | List risk results |
| Alerts | `GET /api/v1/alerts` | List active alerts |
| Alerts | `PATCH /api/v1/alerts/{id}` | Manage an alert |
| Alerts | `GET /api/v1/alerts/{id}/history` | Read alert history |
| Promotions | `POST /api/v1/promotions/runs` | Validate and synchronously evaluate a candidate |
| Promotions | `GET /api/v1/promotions/runs` | List durable promotion runs for the dashboard |
| Promotions | `GET /api/v1/promotions/runs/{run_id}` | Read a durable promotion run |
| Promotions | `POST /api/v1/promotions/runs/{run_id}/approve` | Record the scoped human decision |
| Promotions | `POST /api/v1/promotions/runs/{run_id}/publish` | Record a local publication marker |
| Promotions | `POST /api/v1/promotions/runs/{run_id}/rollback` | Mark an approved/promoted run as rolled back |

## Verification

Run the product checks from the repository root:

```bash
cd apps/api
uv run pytest --cov=app --cov-report=term-missing
uv run pytest tests/test_promotion.py

cd ../web
bun test
bun run lint
bun typecheck
bun run build
```

Latest local evidence:

- API: **98 tests passed** in a clean isolated SQLite database with **89% total coverage**, including **9 promotion tests**; one LangGraph deprecation warning is recorded in the evidence register.
- Web: **7 tests passed**; lint, TypeScript check and production build passed.
- Corrected HTTP benchmark: historical partial evidence only; not rerun in this
  validation and not a production SLO.
- Alembic upgrade, downgrade and re-upgrade pass through migration `012_model_registry_and_drift` on clean isolated SQLite, and the PostgreSQL Compose staging run applied migrations `001`–`012`; the disposable staging run is not production or institutional evidence.
- Skill-bundle quality gate: currently blocked by missing external fixture
  files; this is separate from the API and web product gates.

Evidence and limitations are tracked in
[`docs/quality/evidence-register.md`](docs/quality/evidence-register.md).
Passing local checks do not constitute production, clinical, security or
institutional assurance.

## Engineering documentation

- [`CONTEXT.md`](CONTEXT.md): product boundary, vocabulary and repository rules.
- [`docs/requirements/`](docs/requirements/): requirements and traceability.
- [`docs/architecture/`](docs/architecture/): architecture views and risks.
- [`docs/design/`](docs/design/): UML source diagrams and exports.
- [`docs/adr/`](docs/adr/): canonical architectural decisions.
- [`docs/spec/`](docs/spec/): SDD constitution, specification, plan and tasks.
- [`docs/quality/`](docs/quality/): test plan, catalog and evidence register.
- [`docs/operations/`](docs/operations/): deployment, backup and incident
  runbooks.
- Historical project-organization checkpoint evidence is not included in this
  checkout; no link is presented as current evidence.

## Security and data rules

- Configure `SECRET_KEY` outside the repository.
- Never commit `.env` files, passwords, tokens, private keys or institutional
  data.
- Keep synthetic fixtures clearly labelled.
- Treat `baseline-rules-1` as an operational fallback, not a clinical model.
- Do not connect to SALMI or send institutional notifications without an
  authorised contract and approved implementation ticket.

## Contribution workflow

1. Start from a `status:ready` Ticket in the GitHub Project.
2. Create `issue/<number>-<slug>`.
3. Keep the change within the Ticket seam and acceptance criteria.
4. Add or update automated tests and evidence.
5. Open at most one Pull Request for the Ticket.
6. Keep the Ticket, branch and Pull Request metadata synchronized.

The canonical tracker format is documented in
[`docs/reference/agents/work-item-format.md`](docs/reference/agents/work-item-format.md).
