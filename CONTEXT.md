# DeepPharma Context

## Product context

DeepPharma is an open-source experimental software project for managing
medicine inventory and exploring operational stockout risk with data, a
reproducible ML pipeline and an explicit deterministic fallback. The MVP calls
this result a **baseline determinista de riesgo operativo**, not a clinical
prediction. DeepPharma is not a clinical decision system, does not establish
clinical truth or accuracy, and does not provide a production SALMI integration.

### Primary value actor

The pharmacist needs to consult current inventory, understand operational risk
and manage alerts within an authorised health-center scope.

### Supporting actors

- System administrator: identity, roles, configuration and audit.
- ML engineer: future datasets, experiments and model lifecycle.
- External source: a simulated adapter for a future authorised SALMI or
  public-data source; it is a system actor, not a human role.

### Product boundary

The MVP boundary contains current inventory, validated dataset intake,
deterministic operational-risk baseline, auditable alert lifecycle, backend
RBAC and a simulated external-source adapter. Historical ML training with
restricted data, a real SALMI integration, external notifications and clinical
decisions are outside the MVP.

### Evidence posture

The current business process is an experimental boundary, not a production
claim. Synthetic fixtures are acceptable for this open-source MVP and must
remain labelled as synthetic.

## Repository identity

- **Repository:** DeepPharma
- **Purpose:** Open-source experimental medicine-inventory and stockout-risk
  software project.
- **Canonical skills:** `.agents/skills/`
- **Compatibility view:** `.claude/skills/` (generated symlinks; do not edit by hand)
- **Skill provenance:** `skills-lock.json`

## Project engineering baseline

- **Planning method:** SDD with constitution, spec, plan, tasks and verification.
- **Tracker:** GitHub Issues; spec issues precede implementation tickets.
- **Executable MVP:** inventory, dataset validation/import, deterministic risk
  baseline, auditable alerts, RBAC and simulated SALMI adapter.
- **ML boundary:** the MVP includes reproducible ML training/evaluation using
  synthetic or authorised public data, with real experiment metrics and
  explicit limitations. Clinical or deployment validity is not claimed.
- **Explicitly outside MVP:** using unauthorised private or restricted data and
  connecting to an authorised SALMI contract.
- **Data posture:** synthetic, public or authorised data only; no invented
  metrics or unsupported evidence.
- **Current implementation:** FastAPI/SQLAlchemy/Alembic API and Next.js
  frontend, with SQLite for local development and PostgreSQL-compatible
  configuration.
- **Documentation status:** requirements and architecture describe the current
  engineering baseline; tracker work items are published separately.
- **Repository boundary:** DeepPharma and the Skills bundle share this
  repository context. ADRs remain the source of truth for architectural
  decisions; PDFs and other historical artifacts are not runtime inputs.
  Incompatible contracts require a controlled migration window, a verified
  backup, explicit downtime and rollback by restoration. External deployment
  remains separate from this open-source baseline.

## Local vocabulary

Use the repository name **DeepPharma** and the quirk Skills terms **canonical skill**, **compatibility view**, and **provenance**. Do not assume domain terms, workflows, or deployment details that are not documented in this repository.

Domain definitions and unresolved terms are maintained in
[`docs/glossary.md`](docs/glossary.md). When a domain fact is missing, record it
as an explicit clarification rather than silently choosing a domain meaning.

## Skills operations

- Run the full bundle gate with `node .agents/skills/platform/check-all.mjs`.
- Validate the installation with `node .agents/skills/platform/validate-skills.mjs`.
- Audit semantics with `node .agents/skills/platform/audit-semantics.mjs`.
- Check compatibility drift with `node .agents/skills/platform/fix-compatibility-view.mjs --dry-run`.
- Keep canonical skills and the compatibility view synchronized; preserve symlinks and lockfile hashes.

## Scope discipline

Keep future work limited to the requested change. Preserve repository documentation and ADRs unless explicitly asked to change them.

The reorganization closure is documented in
[`docs/adr/ADR-062-reorganizacion-deep-pharma-y-bundle.md`](docs/adr/ADR-062-reorganizacion-deep-pharma-y-bundle.md).
Open contract, migration, and deployment decisions must remain
visible until separately resolved.

## Required workflow

Refine with `grill-with-docs`, establish the SDD artifacts, publish a spec
Issue, derive tickets, then implement one validated slice at a time. Keep
implementation work traceable to a documented requirement or ticket.
