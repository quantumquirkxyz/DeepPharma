# Architectural Baseline Review

**Status:** MVP architecture approved for planning; implementation and evidence
risks remain open.

## Correspondence

| Element | Document | Status |
|---|---|---|
| Style | `docs/adr/ADR-001-monolito-modular-en-capas.md` | Accepted for MVP |
| Data validation | `docs/adr/ADR-002-validacion-de-datasets.md` | Accepted for MVP |
| Risk baseline | `docs/adr/ADR-003-baseline-de-riesgo.md` | Accepted for MVP |
| SALMI | `docs/adr/ADR-004-salmi-adaptable.md` | Accepted as a boundary |
| Jobs | `docs/adr/ADR-005-jobs-y-evaluacion-asincrona.md` | Accepted with deferred scope |
| Scope | `docs/adr/ADR-006-autorizacion-por-ambito.md` | Accepted as a technical principle |
| Migrations | `docs/adr/ADR-007-migraciones-y-despliegue.md` | Accepted |
| Retention | `docs/adr/ADR-008-retencion-de-datasets.md` | Accepted for synthetic fixtures |

## Verified views

- use cases;
- logic;
- processes;
- implementation;
- deployment;
- data;
- physical model.

The PlantUML sources for the existing views render correctly.

## Baseline gaps

- job contract not yet implemented;
- scope authorization not modeled physically;
- retention policy pending;
- API pagination and limits pending;
- versioned OpenAPI pending;
- worker and scheduler pending;
- `create_all` must be removed before a deployment baseline;
- quality scenarios need measures and an environment.

## Approval criterion

The architecture is considered accepted for planning because:

1. the relevant ADRs have an explicit decision-maker and boundaries;
2. the physical model and API contracts have documented correspondence;
3. migration, authorization, and retention risks have traceable mitigations;
4. a reproducible deployment strategy exists;
5. quality scenarios have designed tests and initial objectives.

The remaining gaps are implementation constraints and verification tickets, not
silent assumptions or authorization to claim production compliance.

Requirements traceability does not turn this proposal into an approved
architecture: authorization, retention, API, jobs, and operations gaps still
require decisions, detailed design, or evidence.
