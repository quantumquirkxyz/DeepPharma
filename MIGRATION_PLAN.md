# DeepPharma Migration Plan

**Status:** Phases 1 and 2 closed; TYPE-001/TYPE-002 mypy debt resolved in PR #128
**Owner:** Orchestrator
**Date:** 2026-12-27
**Scope:** Refactoring and hardening directive supplied for this repository
**Verification:** Repository audit, `npm run docs:check`, local Git history, and
GitHub issue/milestone inventory

## 1. Planning guardrails

This plan is an execution map, not evidence that future work is implemented.
Each implementation row requires a real GitHub Ticket before work begins. The
provisional keys below are planning identifiers only; they are not GitHub issue
numbers.

Every implementation Ticket must:

1. map to the existing hierarchy **Milestone → Parent Spec → Sub-Spec → Ticket
   → `issue/<number>-<slug>` branch → one PR → evidence**;
2. preserve `/api/v1` contracts, adding `/api/v2` only for an authorized
   breaking change;
3. contain tests, documentation, `CHANGELOG.md`, and an evidence-register
   entry in the same PR;
4. use synthetic, public, or explicitly authorized fixtures only;
5. keep SALMI and external notifications simulated, disabled by default, and
   behind an approved contract and Ticket;
6. never claim clinical validity, production readiness, institutional approval,
   or model accuracy.

The orchestrator is the only role authorized to sequence or merge work. Agents
may work in separate worktrees only after a Ticket and branch have been
assigned.

## 2. Phase 0 findings

### Verified repository state

- Current implementation is a modular monolith under `apps/api` and
  `apps/web`.
- API has 20 Alembic migrations and a documented local test baseline; its
  modules are physically flat and commonly combine HTTP, authorization,
  persistence, and domain logic.
- Web is a small Next.js App Router application centered on
  `apps/web/app/InventoryPanel.tsx`, with direct `fetch` calls and no shared
  generated SDK.
- Root uv workspace scaffolding now exists for `apps/api`; Turborepo/Nx,
  tracked CI workflows, and root test/typecheck/lint orchestration remain
  deferred to later Phase 1 Tickets.
- No `apps/agents`, `packages/`, `infra/`, `tests/e2e`, or
  `tests/contract` target layout exists yet.
- `docs/quality/release-evidence-2026-12-09.md` and several linked tracker
  documents remain absent; the evidence register and documentation manifest
  were restored during Phase 0.
- `npm run docs:check` now passes blocking checks with 59 documented advisory
  findings after DOC-003 (#109) cleanup; 54 intentional scope terms and 5
  external tracker-status labels remain accepted false positives.
- GitHub now contains Phase 1–7 milestones #16–#22 and open Phase 1 Tickets
  #105–#108. Issues #25 and #28 referenced by the historical README were
  deleted; the legacy duplicate milestones remain for maintainer disposition.

### Explicitly preserved boundaries

The plan does not add a real SALMI integration, real institutional data,
clinical decision support, autonomous alert actions, or an external model
promotion path. Any future adapter remains a fixture-only contract seam until
an authorized contract and implementation Ticket exist.

## 3. Ticket and phase map

| Phase | Planning key | Role(s) | Parent scope | Deliverable and acceptance gate |
|---|---|---|---|---|
| 0 | `PLAN-001` | Orchestrator | M0 Baseline/governance | This plan, verified repository/tracker audit, explicit blockers, and no fabricated Ticket metadata. |
| 1 | `FOUND-001-UV` → **#105** | Architecture/DevOps | Setup and governance | Complete in PR #110: root uv workspace members and lockfile policy, with compatibility preserved and no behavior change. |
| 1 | `FOUND-001-BUN` → **#106** | Architecture/DevOps | Setup and governance | Complete in PR #112: root Bun workspace policy and compatibility delegation for the current web app. |
| 1 | `FOUND-001-TURBO` → **#107** | Architecture/DevOps | Setup and governance | Complete in PR #113: root `turbo.json` task graph and compatibility scripts for current checks. |
| 1 | `FOUND-001-PRECOMMIT` → **#108** | Architecture/DevOps | Setup and governance | Complete in PR #114: repository pre-commit configuration for applicable lint, format, type, and secret checks. |
| 1 | `FOUND-002` | Architecture/DevOps + Docs | Contracts/governance | Reconcile missing documentation artifacts, restore evidence/catalog/manifest links, and make `npm run docs:check` pass without suppressing findings. |
| 1 | `CI-001` | Architecture/DevOps + Security | Security/verification | Tracked `ci.yml`, `security.yml`, `e2e.yml`, release workflow skeleton, provenance checks, and documented branch-protection requirements. |
| 2 | `API-001` | Backend/API | Backend modular | Typed settings/core and one dependency-injection boundary; route behavior and `/api/v1` remain compatible. |
| 2 | `API-002` | Backend/API | Backend modular | Layer catalog and router/application/domain/infrastructure split for auth/catalog/inventory, with characterization and new layer tests. |
| 2 | `API-003` | Backend/API | Backend modular | Dataset, risk, alerts, jobs, and ML seams migrated incrementally; no router imports SQLAlchemy repositories directly. |
| 2 | `API-004` | Backend/API + Security | Authorization/operations | One centrally enforced JWT scope policy, route inventory, mutation audit logging, rate-limit policy, and protection for `/api/v1/pipeline/load`. |
| 2 | `API-005` | Backend/API + QA | Contracts/verification | Strict typing, Ruff, migration upgrade/downgrade/upgrade gate, and disposable live PostgreSQL evidence. |
| 2 | `TYPE-001` → **#111** | Backend/API + QA | Backend layering | **Complete and closed.** Reconciled the 35-error baseline and assigned the 12 residual findings to TYPE-002 without suppressions. |
| 2 | `TYPE-002` → **#127** | Backend/API + QA | Backend layering | **Complete and closed in PR #128.** Resolved the 12 remaining TYPE-001 errors with zero-error mypy/typecheck gates and no new suppressions. |
| 2 | `API-001-AUTH` → **#115** | Backend/API | Backend layering | **Complete in PR #120.** Layered auth into domain/application/infrastructure boundaries, preserved central scope enforcement, added application tests, and resolved `app/main.py:147,176`. |
| 2 | `API-002-CATALOG` → **#116** | Backend/API | Backend layering | **Complete in PR #121.** Layered catalog into domain/application/infrastructure boundaries, preserved `/api/v1/catalog` behavior, added application tests, and resolved `app/catalog.py:16,28`. |
| 2 | `API-003-INVENTORY` → **#117** | Backend/API | Backend layering | **Complete in PR #122.** Layered inventory into domain/application/infrastructure boundaries, preserved append-only history and `/api/v1/inventory` behavior, added application tests, and resolved the six owned mypy errors. |
| 2 | `API-006-INVENTORY-PORT` → **#123** | Backend/API | Backend layering | **Complete in PR #124.** Defined and tested inventory write/read/join ports and the SQLAlchemy adapter for cross-context consumers. |
| 2 | `API-004-DATASETS` → **#118** | Backend/API | Backend layering | **Complete in PR #125.** Migrated dataset inventory writes through `InventoryWritePort`, preserved transactional append-only history, resolved the five owned mypy errors, and added real-path tests. |
| 2 | `API-005-RISK` → **#119** | Backend/API | Backend layering | **Complete in PR #126.** Migrated risk evaluation, prediction, and alert inventory access through `InventoryReadPort`, preserved `baseline-rules-1`, and resolved the eight owned mypy errors. |
| 2 | `API-005-RISK-LAYERING` → **#147** | Backend/API | Backend layering | **Complete in this PR.** Moved pure coverage and stock-classification policies into `app/domain/risk/` and `evaluate_inventory()` into `app/application/risk/`, preserving the `InventoryReadPort` boundary and `baseline-rules-1`. |
| 3 | `WEB-001` | Frontend | Frontend/contracts | Playwright baseline against fixture API before legacy removal; preserve current login/inventory/history behavior. |
| 3 | `WEB-002` | Frontend | Frontend/contracts | Feature-sliced App Router structure and decomposed dashboard components with explicit loading/error/empty states and accessibility tests. |
| 3 | `SDK-001` | Frontend + API | Contracts | OpenAPI-generated/versioned `packages/ts-sdk`, runtime boundary validation, stale-codegen CI failure, and migrated domains with no hand-written fetch calls. |
| 3 | `WEB-003-DATASETS` → **#135** | Frontend | Frontend/contracts | **Closed after audit.** No dataset UI exists in the current baseline; a historical partial JSON workspace was intentionally removed by `106c75a` while narrowing the evidence-pinned baseline. Future dataset UI requires a new feature Ticket, not a migration of current code. |
| 4 | `AGENT-001` | Agents service | Agent tooling/contracts | Independently managed `apps/agents` service, typed graph state, versioned `/api/v1/agents/...` OpenAPI, feature flags off by default, and fixture contract tests. |
| 4 | `AGENT-002` | Agents service + API | Agent tooling/operations | Shared typed Python client, correlation/trace propagation, read-only validation/risk graphs, explicit allow-listed tools, and human confirmation for mutations. |
| 4 | `AGENT-003` | Agents service + Docs | Agent tooling | Human-review-only release-notes/evidence draft graph; no automatic file or release mutation. |
| 5 | `ML-001` | Data Science/ML | Data ML and jobs | `packages/py-ml` pipeline interfaces for ingest/features/train/evaluate/registry/drift with synthetic fixtures and model-card contracts. |
| 5 | `ML-003` | Data Science/ML + Security | Risk/fallback | Feature-flagged serving/canary/registry contract only; disabled until external registry and acceptance evidence exist. |
| 6 | `QA-001` | QA/Testing | Verification | Explicit API/web coverage thresholds, contract tests, Hypothesis/property tests for validation/risk, and reproducible Playwright flows. |
| 6 | `QA-002` | QA/Testing | Operations | Reproducible k6/Locust smoke tests for inventory and risk; results are performance evidence, not production SLOs. |
| 6 | `SEC-001` | Security/Compliance | Security/operations | Extended gitleaks, dependency audit, SAST, CORS/JWT review, provenance gate, and threat model with explicit non-goals. |
| 7 | `DOC-001` | Documentation/Spec | All parents | Synchronize CONTEXT, README status/API surface, specs, ADRs, architecture/design views, requirements traceability, changelog, and evidence register. |
| 7 | `DOC-002` | Orchestrator + Docs | Governance/release | Final report of actual Tickets/PRs, coverage delta, security findings, verified evidence, and explicit incomplete items. |
| 7 | `DOC-003` → **#109** | Documentation/Spec | Phase 7 — Documentation and evidence sync | Resolve the documented DOC-003 advisory findings through explicit vocabulary review; accepted synthetic-boundary terms and external tracker-status labels remain visible. |

The actual GitHub issue number must replace each planning key in branch and PR
metadata after the maintainer creates or restores the corresponding Ticket.

## 4. Sequencing and dependencies

```text
PLAN-001
  └─> FOUND-001-UV (#105) ─┐
      FOUND-001-BUN (#106) ├─> FOUND-001-TURBO (#107) ─> FOUND-001-PRECOMMIT (#108)
                           └─> FOUND-002 ─> CI-001
                  ├─> API-001 ─> API-002 ─> API-003 ─> API-004 ─> API-005
                  ├─> WEB-001 ─> WEB-002 ─> SDK-001
                  └─> SEC-001
API-005 + TYPE-001 + SDK-001 ─> AGENT-001 ─> AGENT-002 ─> AGENT-003
API-003 ─> ML-001 ─> ML-003
API-005 + WEB-002 + AGENT-001 ─> QA-001 ─> QA-002
All landed work ─> DOC-001 ─> DOC-002
```

Parallel work is permitted only where the dependency graph allows it and only
in isolated Ticket worktrees. Documentation and evidence updates remain part of
each Ticket; `DOC-001` is the final consistency pass, not a substitute for
per-PR updates.

### Phase 5 scope update

The 30-day consumption-based coverage and `INDETERMINADO` behavior was
implemented before this directive in commit `5e4e6aa` and verified during the
Phase 3 documentation audit. #147 now completes its previously missed Phase 2
layering: pure policies are in `app/domain/risk/` and persistence orchestration
is in `app/application/risk/`. It is not a Phase 5 deliverable.

The remaining Phase 5 scope is:

- consolidate the ML pipeline into `packages/py-ml`, including ingest,
  features, training, evaluation, registry, and drift interfaces;
- define and maintain model cards; and
- deliver the feature-flagged promotion-platform serving/canary/registry work,
  disabled until the required external contract and acceptance evidence exist.

### Phase 5 scope correction: risk/fallback is pre-existing

Phase 5 does **not** include new risk/fallback work. The risk/fallback scope
was implemented and verified before this Phase 5 plan through #145, #146, and
#147; it is not a new Phase 5 Ticket or dependency. New Phase 5 work begins
with ML pipeline consolidation, model cards, and feature-flagged
promotion-platform scaffolding.

## 5. Definition-of-done checklist

The orchestrator blocks a merge unless the Ticket has:

- passing build, lint, format, typecheck, and tests for every affected package;
- a recorded coverage value that does not regress from the established baseline;
- migration and contract evidence where applicable;
- security/dependency findings resolved or risk-accepted in the evidence
  register;
- same-PR updates to relevant docs, `CHANGELOG.md`, and
  `docs/quality/evidence-register.md`;
- no clinical claim, real SALMI connection, unauthorized data, or unapproved
  autonomous action;
- synchronized Ticket, branch, PR, labels, and evidence metadata.

### Branch-protection exception recorded after Phase 4

The `main` branch protection configuration requires the eleven CI/security
status contexts, strict up-to-date branches, disabled force pushes/deletions,
and conversation resolution. `enforce_admins` remains **false deliberately**:
this is a single-account workflow with no practical administrator-bypass risk
at present. This is an explicit accepted exception, not an unimplemented
branch-protection setting; revisit it if repository ownership or the workflow
changes.

## 6. Historical Phase 0 blockers and disposition

1. The Phase 1–7 GitHub milestone hierarchy now exists; the historical
   5/5/18/18 directive structure was not independently verifiable and is not an
   active implementation blocker.
2. Duplicate legacy milestones remain historical GitHub administration; no
   Phase 1–3 implementation depends on renaming or deleting them.
3. The coverage baseline is approved by the current **197 API tests at 92%**.
4. The Phase 1 documentation/CI Tickets were created and completed; remaining
   documentation advisory work is tracked only by DOC-003 / #109.

## 7. Audit evidence

- Revision audited: `e68086d` on branch `main`.
- Date: 2026-12-27.
- Commands: repository inventory, Git history/status inspection, GitHub issue and
  milestone inventory, and `npm run docs:check`.
- Result: local code baseline preserved; documentation gate failed with 66
 findings; no implementation claim is made by this plan.

## 8. GitHub artifacts created

Created on 2026-12-27 using the authenticated GitHub API. Phase 0 is
consolidated as complete; the seven active phase milestones are:

| Phase | Milestone |
|---|---|
| Phase 1 — Monorepo foundation | #16 |
| Phase 2 — Backend layering | #17 |
| Phase 3 — Frontend restructuring | #18 |
| Phase 4 — LangGraph agents service | #19 |
| Phase 5 — ML/data pipeline hardening | #20 |
| Phase 6 — Quality, security and observability | #21 |
| Phase 7 — Documentation and evidence sync | #22 |

Phase 1 workstream Tickets:

| Planning key | Issue | URL |
|---|---:|---|
| `FOUND-001-UV` | #105 | https://github.com/quantumquirkxyz/DeepPharma/issues/105 |
| `FOUND-001-BUN` | #106 | https://github.com/quantumquirkxyz/DeepPharma/issues/106 |
| `FOUND-001-TURBO` | #107 | https://github.com/quantumquirkxyz/DeepPharma/issues/107 |
| `FOUND-001-PRECOMMIT` | #108 | https://github.com/quantumquirkxyz/DeepPharma/issues/108 |
| `DOC-003` | #109 | https://github.com/quantumquirkxyz/DeepPharma/issues/109 |

Tickets #105–#108 were merged in PRs #110, #112, #113, and #114. Tickets #115
and #116 were merged in PRs #120 and #121. Tickets #117 and #123 were merged
in PRs #122 and #124. Ticket #118 was merged in PR #125. Ticket #119 is active
on branch `issue/119-risk-alerts-bounded-context`.

## 9. Ticket #105 evidence

- Root `pyproject.toml` declares the `apps/api` uv workspace member.
- Root `uv.lock` is generated by uv and is used by `uv sync --frozen`.
- `apps/api/pyproject.toml`, `apps/api/uv.lock`, and application source remain
  in place as compatibility shims.
- No API route, schema, migration, or business-logic file was moved.

## 10. Ticket #106 evidence

- Root `package.json` declares a private Bun workspace with `apps/web` as its
  sole current JavaScript member.
- Root scripts delegate build, test, lint, typecheck, and E2E commands to the
  existing `apps/web` package.
- No web application source, route, component, or package dependency was moved.

## 11. Ticket #107 evidence

- Root `turbo.json` defines `build`, `lint`, `test`, and `typecheck` tasks for
  the Bun workspace package plus explicit `//#api:*` root tasks for uv-managed
  API commands.
- `build:all`, `lint:all`, `test:all`, and `typecheck:all` are single-root
  compatibility commands that invoke both ecosystems.
- No API or web business logic was moved, and no pre-commit work was included
  in that Ticket.


## 12. Ticket #108 evidence

- Root `.pre-commit-config.yaml` defines local blocking hooks for Ruff, mypy,
  ESLint, Prettier, and gitleaks.
- Ruff and mypy run the complete `apps/api` commands used by Turbo; mypy is not
  made non-blocking and therefore surfaces the same 35 known TYPE-001 errors.
- ESLint runs the complete `apps/web` lint command; Prettier checks staged
  supported text files; gitleaks scans staged content.
- No application business logic was moved, and Tickets #111 or #107 were not
  modified.


## 13. Ticket #115 evidence

- Auth logic now has domain entities/value objects, application use cases,
  infrastructure JWT/password/repository adapters, and a thin auth router.
- `app/auth.py` is a compatibility shim for unchanged bounded contexts.
- The two owned mypy errors are resolved; the full API mypy baseline is now 33
  errors, with the remaining errors owned by TYPE-001 and later Tickets.
- Existing modules `catalog.py`, `inventory.py`, `datasets.py`, and `risk.py`
  were not modified.


## 14. Ticket #116 evidence

- Catalog logic now has domain entities, application list use cases,
  infrastructure SQLAlchemy queries, and a thin catalog router.
- `app/catalog.py` remains a compatibility export for the router.
- The two owned mypy errors are resolved; the full API mypy baseline is now 31
  errors.
- Existing auth, inventory, datasets, and risk implementation files were not
  modified.


## 15. Ticket #117 evidence

- Inventory logic now has domain policy/entities, application use cases,
  infrastructure persistence adapters, and a thin inventory router.
- `app/inventory.py` remains a compatibility export for the router.
- The six owned mypy errors are resolved; the full API mypy baseline is now 25
  errors.
- Direct persistence coupling was found in `datasets.py` and `risk.py`; those
  files were intentionally not modified and the coupling is reported for later
  Ticket sequencing.


## 16. Ticket #123 evidence

- Defined `InventoryWritePort` and `InventoryReadPort` with stable DTOs and
  external-session transaction ownership.
- Extended `SqlAlchemyInventoryRepository` with versioned upsert/history,
  scoped reads, and join-supporting identifiers.
- Added contract tests for `DATASET` writes, append-only history, version
  conflicts, session reuse, scoped DTOs, and join keys.
- Datasets and risk remain unchanged; their migrations remain assigned to #118
  and #119 after #123.


## 17. Ticket #118 evidence

- Dataset inventory writes now use `InventoryWritePort`; direct inventory ORM
  imports and the direct persistence implementation were removed from
  `datasets.py`.
- The port received one additive `#123 interface addition` to distinguish a
  missing expected version from a stale version while preserving 422/409 API
  behavior.
- Real dataset-path tests verify `DATASET` append-only history and version
  conflict behavior.
- The five owned mypy errors are resolved; the full API baseline is now 20
  errors.


## 18. Ticket #119 evidence

- Risk inventory evaluation now consumes `InventoryReadPort` DTOs; direct
  `InventarioActual` imports and inventory joins were removed from `risk.py`.
- Prediction and alert list, update, and history authorization resolve stable
  inventory IDs through the port, while risk queries remain scoped to risk
  entities.
- The deterministic `baseline-rules-1` fallback remains unchanged.
- The eight owned mypy errors in `risk.py` and `main.py` are resolved; the full
  API baseline is now 12 errors.
- No inventory port addition was required; the existing read DTO and join-key
  contract was sufficient.
- Issue #147 closes the residual layering gap surfaced by #145/#146: pure risk
  policies now live under `app/domain/risk/`, and `evaluate_inventory()` lives
  under `app/application/risk/` while consuming the port's stable DTOs.


## 19. Phase 2 closure summary

Phase 2 backend layering Tickets #115–#119, #123, and #147 are functionally
complete:

- PRs #120, #121, #122, #124, #125, and #126 merged the five bounded-context
  migrations plus the inventory cross-context port.
- Verification: **195 API tests + 5 web tests**, with **92% API coverage**.
- Mypy decreased from the original **35 errors to 12**. All **23
  layering-deferred errors** were resolved across the five owned Tickets, with
  **0 regressions introduced**.
- The remaining 12 errors are the nine original design-decision findings and
  three original trivial candidates, tracked by TYPE-001 #111; they were not
  introduced by Phase 2.
- Issue #147 formally closes the risk layering gap; no Phase 4 or Phase 5
  implementation work is included in this closure.


## 20. Ticket #127 / TYPE-002 evidence

- Created Issue #127 under Milestone #17 and branch
  `issue/type-002-close-mypy-debt` from `main`.
- Fixed the three original trivial findings in `worker.py`, `ml_pipeline.py`,
  and `jobs_api.py`.
- Fixed the nine original design-decision findings in `model_registry.py` and
  `security_hardening.py`.
- SQLAlchemy's typed `DeclarativeBase` pattern is used for the registry base; no
  `type: ignore` suppressions were added.
- `uv run --with mypy mypy app` reports **0 errors** and `typecheck:all` exits
  successfully.
- Focused tests pass 61/61; the complete suite passes **195 API tests + 5 web
  tests** at **92% coverage**.
- **Status:** complete in PR #128; Issue #111 and Issue #127 are closed.


## 21. Consolidated Phase 1 + Phase 2 closure summary

Phases 1 and 2 are fully complete, including the residual risk layering gap
closed by #147.

### Phase 1 — monorepo foundation

- Tickets #105–#108 were merged in PRs #110, #112, #113, and #114.
- Root uv/Bun/Turbo/pre-commit foundations and the required compatibility gates
  are in place.

### Phase 2 — backend layering and typing

- Tickets #115–#119 and #123 were merged in PRs #120, #121, #122, #125,
  #126, and #124 respectively.
- TYPE-001 (#111) was reconciled and closed after TYPE-002 (#127) resolved the
  remaining 12 findings in PR #128.
- Final verification: **195 API tests + 5 web tests**, **92% coverage**, and
  **0 mypy errors**; `typecheck:all` exits successfully.
- Security verification reports **0 security findings**: gitleaks found no
  leaks and pip-audit found no known vulnerabilities.
- `npm run docs:check` retains **60 deferred documentation findings**, tracked
  explicitly in DOC-003 / #109; these are advisory and do not block the Phase 1
  and Phase 2 closure.

No Phase 3 work is included in this closure.
