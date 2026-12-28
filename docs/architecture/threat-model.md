# Threat model

- Status: Current boundary documentation
- Date: 2026-12-28
- Owner: Security/Compliance scope
- Scope: Authentication, data, service trust boundaries, and residual risks
- Verification: API authorization tests, agents contract tests, CI security gates,
  and branch-protection API evidence

This is a lightweight threat model for the current repository boundary. It
describes implemented controls and residual risks; it is not a security
certification, clinical safety assessment, or production deployment claim.

## Assets and security objectives

| Asset or objective                          | Protection goal                                                                     |
| ------------------------------------------- | ----------------------------------------------------------------------------------- |
| Bearer identities and JWT claims            | Do not disclose secrets; reject invalid or insufficient tokens                      |
| Inventory, dataset, risk, and alert records | Enforce authorized center scope and audit mutations                                 |
| Trace and correlation identifiers           | Preserve request-to-operation accountability without treating them as credentials   |
| Database files and connection credentials   | Keep persistence local/configured securely and outside source control               |
| Agent tools and proposals                   | Keep tools allow-listed, read/validation-oriented, and human-reviewed before writes |
| CI and release integrity                    | Block known secrets/dependencies/SAST findings and require protected status checks  |

## Trust-boundary map

```text
Browser / apps/web
        |
        | versioned HTTP /api/v1, bearer token, trace headers
        v
apps/api FastAPI boundary
        |
        +--> domain/application authorization and workflows
        |
        +--> SQLite local file or configured PostgreSQL-compatible database
        |
        +--> local registry, drift, queue, and simulated adapters

apps/agents independent service
        |
        +--> packages/py-core typed API transport --> apps/api
        |
        +--> LangGraph graphs with explicitly bounded tools

External services and real SALMI sources are outside the accepted boundary.
```

### Boundary assumptions

- `apps/web` is an untrusted client. It must not be treated as an authorization
  boundary or a second source of business rules.
- `apps/api` is the central HTTP, authentication, authorization, persistence,
  and domain-policy boundary.
- `apps/agents` is independently packaged and communicates with the API through
  the typed `packages/py-core` client rather than reaching API persistence.
- External services, external registries, real SALMI sources, and notification
  providers are simulated or deferred seams, not current integrations.

## Authentication and authorization

### JWT and scope derivation

1. A caller obtains a bearer token through `POST /api/v1/token`.
2. The API's `OAuth2PasswordBearer` extracts the token and declares the
   supported scopes: `inventory:read`, `inventory:write`, and `alerts:manage`.
3. The single central dependency `get_current_user` validates the token and
   requested scopes through `validate_scope` and the JWT adapter.
4. Route dependencies use `require_scope(scope)`, so scope checks are not
   reimplemented independently in each router.
5. `authorized_center_ids()` derives the user's explicitly assigned facility IDs;
   an empty facility mapping does not expose data.

The #115 auth layering established the central dependency boundary. Invalid
tokens return an authentication error, insufficient scope is denied, and
mutations require an auditable authorization outcome under ADR-006.

### Roles and administration

- Role-derived scopes are part of the token/authentication contract.
- Users cannot elevate their own privileges.
- There is no `/api/v1/admin` route group and no users/roles management API or UI.
- Administrative role mapping, reports/exports, and privileged operational
  workflows are outside the current implementation and require new Tickets.

### Threats and controls

| Threat                            | Current control                                                | Residual risk                                                                      |
| --------------------------------- | -------------------------------------------------------------- | ---------------------------------------------------------------------------------- |
| Forged or expired bearer token    | JWT validation and central scope dependency                    | Secret rotation and production identity operations are deployment responsibilities |
| Scope confusion or route omission | `require_scope()` and negative authorization tests             | A newly added route could omit the dependency without review                       |
| Cross-center data access          | `authorized_center_ids()` plus application/port filtering      | Correctness depends on every consumer using the central application boundary       |
| Privilege escalation              | No self-service role management; deny-by-default authorization | Administrator governance is outside the single-account repository workflow         |
| Replay or duplicate mutation      | Idempotency keys and optimistic versions where applicable      | Persistence and client retry behavior still require operational monitoring         |

## Data at rest and in transit

### At rest

- The default local database is a SQLite file.
- PostgreSQL-compatible configuration is supported through `DATABASE_URL`.
- Alembic owns schema migrations; local registry, drift, audit, and queue records
  are persistence seams rather than external guarantees.
- `SECRET_KEY`, database credentials, passwords, tokens, and private keys must
  remain outside the repository. The README explicitly requires configuring
  `SECRET_KEY` externally and forbids committing `.env` files or credentials.
- Local database files and generated artifacts must be treated as sensitive
  operational state and excluded from source control.

### In transit

- The browser communicates with the API over the versioned HTTP contract and
  bearer authentication; trace and correlation headers support accountability.
- Local development examples use loopback HTTP. TLS termination, certificate
  management, network segmentation, and secure proxy configuration are not
  claimed by this repository.
- Service-to-service agent calls use the typed client and preserve trace and
  correlation context, but production transport hardening remains a deployment
  responsibility.

## Agent and tool trust boundaries

The #154 dataset-validation graph is backend-only and uses a short-lived,
matching proposal plus explicit approval before its single API write. It does
not reach SQLAlchemy directly, and it requires idempotency and trace context.

The #156 release-notes graph exposes only a text-draft tool. It has no repository,
Git, release, or file-write capability; a human must verify the draft and
perform any separately authorized action. The risk-triage graph is read-only.

These safeguards reduce tool abuse and accidental mutation, but they do not
make an agent an authorization replacement. The API remains the enforcement
boundary, and future tools require explicit allow-listing, contract tests, and
human-review semantics.

## Explicit Part 0 non-goals

The current repository explicitly does **not** include:

- real SALMI integration;
- clinical use, diagnosis, treatment, triage, or clinical decision support;
- institutional or patient data;
- claims of clinical validity, institutional performance, or production safety;
- autonomous clinical, inventory, alert, model-promotion, or release action;
- an external model registry, real model serving, or live canary evaluation.

All Phase 5 ML tests and model-card evidence use synthetic fixtures only.

## CI, branch protection, and residual risks

The repository now has blocking gitleaks, pip-audit, JavaScript dependency
audit, CodeQL, CI, and SDK-drift gates. GitHub branch protection requires the
eleven exact status contexts, strict branches, resolved conversations, and
disallows force pushes and deletions.

Known residual risks are explicit:

1. `enforce_admins: false` is a deliberate documented exception for the current
   single-account workflow. It must be revisited if ownership or workflow
   changes.
2. The #170 promotion-platform scaffold is disabled by default. It defines
   contract states, model-card preconditions, traceability, fallback, and
   rollback hooks only; real serving, canary evaluation, and external registry
   publication remain unimplemented.
3. LangGraph tool-scoping and human-review safeguards from #154 and #156 reduce
   mutation risk but do not eliminate implementation, dependency, or deployment
   risk.
4. The application is not a production security certification. Deployment
   controls, TLS, secret rotation, administrator governance, monitoring, and
   incident response remain environment-specific responsibilities.

## Verification references

- [ADR-006: Scoped authorization](../decisions/ADR-006-authorization.md)
- [System overview](system-overview.md)
- [Agents service](agents-service.md)
- [Model cards](model-cards.md)
- [Promotion platform](promotion-platform.md)
- [README security and data rules](../../README.md#security-and-data-rules)
