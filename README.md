# DeepPharma

<img alt="Version" src="https://img.shields.io/badge/version-4.8.0-facc15?style=flat-square&labelColor=0f172a" />

DeepPharma is open-source experimental software for medicine-inventory
management and operational stockout-risk exploration. It is a local,
reproducible engineering baseline—not a clinical decision system, a source of
clinical truth, or a production SALMI integration.

> **Current status:** the refactor is complete: this repository is a layered
> uv/Turborepo monorepo with an independently auditable agents service and
> GitHub-enforced CI/security gates. It remains experimental software; clinical
> use, production deployment and external-system integration are outside scope.

## What exists today

### Layered monorepo baseline

- FastAPI API with SQLite local development and PostgreSQL-compatible
  configuration.
- JWT authentication with role-derived scopes.
- Medicine and health-center catalogs.
- Inventory read/update flow with inventory history.
- Dataset validation with row-level errors and immutable validation records.
- Reproducible local ML pipeline with temporal validation, digests, metrics and operational explanations.
- Local model registry/drift services with migrations `018`–`019`, lifecycle
  audit events and kill-switch semantics.
- Durable local worker queue with leases, retries, idempotency and cancellation.
- Structured redacted observability, correlation/trace IDs and `GET /ready`.
- No administrative users/roles management API or UI exists in this codebase.
  Reports/exports are not exposed as a public web route group; any future admin
  feature must be separately ticketed.
- Deterministic operational-risk baseline (`baseline-rules-1`).
- Basic alert creation, acknowledgement and history.
- Alembic migration chain through the current local schema.

### Explicitly out of scope or incomplete

The following capabilities are not provided by this baseline:

- The API and web risk view implement 30-day consumption-based coverage and
  explicit `INDETERMINATE` handling; this remains an operational baseline, not
  a clinical decision system.
- Real model serving, external registry publication and canary health evaluation
  remain **not implemented**. #170 provides only a disabled-by-default
  contract scaffold; it does not make any of these capabilities live.
- Production drift alerting, collector/dashboard ownership and operational SLOs.
- Restricted audit queries with integrity verification.
- External notification delivery and retry. Critical notification intent is
  recorded idempotently in the local database.
- Retention and incident-response controls beyond the local authorization and
  kill-switch seams.
- External security assessment and release verification beyond the local checks
  listed below.
- The web feature folders currently provide auth, catalog, inventory, and
  risk/alerts. No web dataset, reports/exports, or admin/users/roles management
  UI exists; any future admin implementation is a new, separately-ticketed
  feature rather than a migration.

A promotion workflow has a disabled-by-default contract scaffold for tests only;
real serving, canary evaluation, external registry publication, and a promotion
UI are not implemented. Its API contract, states, traceability, fallback,
rollback and known UI gap are documented in
[`docs/architecture/promotion-platform.md`](docs/architecture/promotion-platform.md).

Use synthetic, public, or explicitly authorised data only. No restricted data or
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

The public GitHub Project is the delivery index for the current work:

- [DeepPharma — MVP Project](https://github.com/users/quantumquirkxyz/projects/31)
- [Repository](https://github.com/quantumquirkxyz/DeepPharma)
- 5 milestones, 5 Parent Specs, 18 Sub-Specs and 18 Tickets.
- All work items are assigned to `quantumquirkxyz`.
- The previously documented issue references #25 and #28 were deleted from the
  remote tracker; current Ticket status must be restored before implementation
  work is assigned.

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

The local API also exposes `GET /ready` for dependency readiness, dataset
routes under `/api/v1/datasets`, risk-evaluation routes, and local job/runtime
seams. Registry/drift services and the worker queue are local service seams,
not external production integrations.

| Area      | Endpoint                             | Purpose                             |
| --------- | ------------------------------------ | ----------------------------------- |
| System    | `GET /api/v1/health`                 | Service liveness                    |
| System    | `GET /ready`                         | Database-backed service readiness   |
| Auth      | `POST /api/v1/token`                 | Obtain a scoped bearer token        |
| Catalog   | `GET /api/v1/catalog/medicamentos`   | List medicines                      |
| Catalog   | `GET /api/v1/catalog/centros-salud`  | List health centers                 |
| Inventory | `GET/POST /api/v1/inventory`         | Read or update current stock        |
| Inventory | `GET /api/v1/inventory/{id}`         | Read one inventory record           |
| Inventory | `GET /api/v1/inventory/{id}/history` | Read inventory history              |
| Datasets  | `GET/POST /api/v1/datasets`          | List or persist dataset intake      |
| Datasets  | `POST /api/v1/datasets/validate`     | Validate dataset intake             |
| Risk      | `POST /api/v1/risk/evaluate`         | Evaluate the deterministic baseline |
| Risk      | `GET /api/v1/predictions`            | List risk results                   |
| Alerts    | `GET /api/v1/alerts`                 | List active alerts                  |
| Alerts    | `PATCH /api/v1/alerts/{id}`          | Manage an alert                     |
| Alerts    | `GET /api/v1/alerts/{id}/history`    | Read alert history                  |
| Alerts    | `GET /api/v1/alerts/{id}/revisions`  | Read alert revisions                |
| Jobs      | `POST /api/v1/jobs`                  | Create a local job                  |
| Jobs      | `GET /api/v1/jobs/{job_id}`          | Read a local job                    |
| Jobs      | `POST /api/v1/jobs/{job_id}/cancel`  | Cancel a local job                  |
| ML        | `GET /api/v1/ml/contract`            | Read the local ML contract          |
| Pipeline  | `POST /api/v1/pipeline/load`         | Load a local pipeline payload       |

The legacy `POST /token` and health aliases remain compatibility routes. There
is no `/api/v1/admin` route group and no users/roles management endpoint.

## Verification

Run the product checks from the repository root:

```bash
cd apps/api
uv run pytest --cov=app --cov-report=term-missing

cd ../web
bun test
bun run lint
bun typecheck
bun run build
```

Latest local evidence:

- API: **195 tests passed** in a clean isolated SQLite database at **92%
  coverage**; two known dependency warnings are recorded in the test evidence.
- Web: **15 unit tests passed**; lint, TypeScript check and production build
  passed.
- Corrected HTTP benchmark: historical partial evidence only; not rerun in this
  validation and not a production SLO.
- Alembic upgrade, downgrade and re-upgrade pass through the current migration
  head `020_access_denied_events` on clean isolated SQLite. PostgreSQL runtime
  execution is not claimed by this local evidence.

Evidence and limitations are tracked in
[`docs/quality/evidence-register.md`](docs/quality/evidence-register.md).
Passing local checks do not establish clinical validity, production readiness,
security certification or external-system compatibility.

## Engineering documentation

- [`CONTEXT.md`](CONTEXT.md): product boundary, vocabulary and repository rules.
- [`docs/decisions/`](docs/decisions/): accepted technical decisions.
- [`docs/reference/`](docs/reference/): stable API and configuration contracts.
- [`docs/operations/`](docs/operations/): local operation, recovery and incidents.
- [`docs/quality/`](docs/quality/): executable checks, evidence and limitations.
- Historical project-organization checkpoint evidence is not included in this
  checkout; no link is presented as current evidence.

## Security and data rules

- Configure `SECRET_KEY` outside the repository.
- Never commit `.env` files, passwords, tokens, private keys or restricted data.
- Keep synthetic fixtures clearly labelled.
- Treat `baseline-rules-1` as an operational fallback, not a clinical model.
- The SALMI connection is simulated/future only. Do not connect to a SALMI
  instance or send external notifications without an authorised data contract,
  an implementation ticket and an explicit review of the integration boundary.

## Contribution workflow

1. Start from a `status:ready` Ticket in the GitHub Project.
2. Create `issue/<number>-<slug>`.
3. Keep the change within the Ticket seam and acceptance criteria.
4. Add or update automated tests and evidence.
5. Open at most one Pull Request for the Ticket.
6. Keep the Ticket, branch and Pull Request metadata synchronized.

The canonical tracker format is documented in
[`docs/engineering/tracker-design.md`](docs/engineering/tracker-design.md).
