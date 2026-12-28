# Changelog

All notable repository changes are recorded here. Entries describe repository
evidence only and do not imply clinical validity or production readiness.

## [Unreleased] — 2026-12-27

- Completed DOC-003/#109 advisory cleanup: removed synthetic-safety wording
  that was genuinely misleading, reclassified incidental research-token matches,
  and documented 59 remaining advisory matches as intentional boundary language
  or external tracker vocabulary. No checker findings were hidden or suppressed.
- Started #166 on `issue/166-release-workflow`: added release-only GHCR image
  publication for API, agents, and web with version/ref tags, SHA tags,
  provenance, and SBOM metadata. Pull requests receive a #156 API-generated
  release-notes draft as a comment for human review; the workflow never writes
  `VERSION` or `CHANGELOG.md`. `VERSION` remains the DeepPharma repository
  version, currently 0.1.0, and release publication is not a required PR gate.
- Started #167 on `issue/167-e2e-local-and-ci`: added a standard Docker
  Compose stack for disposable PostgreSQL, API, agents, and standalone web
  services; local Kiri-backed runtime instructions; generated-contract probes;
  and a GitHub Actions Compose/Playwright workflow using standard Docker.
  Documentation and infrastructure only; no application runtime code changed.
- Started #168 on `issue/168-threat-model-doc`: added the lightweight threat
  model covering central JWT scope enforcement, persistence and secret
  boundaries, app/service trust boundaries, Part 0 non-goals, agent safeguards,
  and documented residual risks. Documentation-only; no runtime behavior changed.
- Started #170 on `issue/170-promotion-platform-scaffolding`: added a
  disabled-by-default, contract-only promotion scaffold with lifecycle states,
  traceability, model-card preconditions, fallback/rollback hooks, and
  manually enabled test coverage. Real serving, canary evaluation, and external
  registry publication remain explicitly unimplemented.
- Started #172 on `issue/172-model-cards`: documented the model-card format and
  the current `baseline-rules-1` deterministic fallback card, including
  synthetic-only provenance and an explicit non-clinical disclaimer. API
  prediction metadata references the card; the non-serving nearest-centroid
  experiment artifact remains forward-looking until #170 is authorized.
- Started #171 on `issue/171-consolidate-ml-pipeline`: added the
  `deeppharma-py-ml` uv workspace member with synthetic-only ingestion,
  feature-engineering, training, evaluation, registry-publication, and drift
  monitoring stage interfaces. The API keeps a compatibility boundary while
  `baseline-rules-1` remains an explicit deterministic fallback; no risk/fallback
  layering or real/institutional data path was changed.
- Corrected #162's release-notes feature-flag boundary: `RELEASE_NOTES_AGENT_ENABLED`
  is now evaluated during app construction, so unset/false applications do not
  register or advertise the route in OpenAPI; enabled applications register the
  working plain-text route. Added schema presence/absence and behavior coverage.
- Started #156 on `issue/156-release-notes-agent`: added an opt-in,
  human-review-only LangGraph release-notes draft route. Its typed PR metadata
  input and sole `draft_changelog_entry(text)` tool produce plain-text drafts
  only; missing or conflicting evidence is flagged for review and no repository,
  Git, release, or write capability is exposed.
- Started #154 on `issue/154-dataset-validation-assistant`: added a typed
  LangGraph dataset-validation assistant at
  `POST /api/v1/agents/dataset-validation`. Its first invocation is a
  proposal-only dry run with no transport or persistence; it creates a
  short-lived UUID proposal and requires a separate matching
  `proposal_id` + `approval=true` follow-up before it writes through
  `packages/py-core`. It requires idempotency, rejects unknown/expired or
  mismatched proposals without persistence, explains row-level errors, preserves
  correlated tracing, and explicitly keeps inventory mutation behind human
  review.
- Started #155 on `issue/155-risk-triage-assistant`: added a typed,
  deterministic LangGraph risk-triage pilot exposed at
  `POST /api/v1/agents/risk-triage`. It reads predictions and alerts only
  through `packages/py-core`, has no mutating tools, and includes real
  agents-to-API graph/tracing integration coverage.
- Started #153 on `issue/153-observability-wiring`: added agents structured
  request logging and OpenTelemetry spans while preserving the existing
  `X-Trace-Id` / `X-Correlation-Id` contract. API request events now retain the
  same IDs, and an integration test proves one correlated trace across an
  agents request, the #152 client, and the API.
- Started #152 on `issue/152-shared-typed-python-client`: added the
  `packages/py-core` uv workspace member with typed API/agents transport,
  bearer-token login, bounded idempotency-aware retries, and shared
  trace/correlation header propagation. Contract tests validate the client
  surface against the checked OpenAPI artifacts; no graph-specific logic was
  added.
- Started #151 Phase 4 agents scaffolding on `issue/151-agents-service-scaffolding`:
  added the independent `apps/agents` uv workspace member, versioned health and
  readiness endpoints, a checked agents OpenAPI artifact, and root Turbo
  build/lint/test/typecheck wiring. No LangGraph graphs or shared client were
  added.
- Closed #135 after auditing the current web tree and Git history: no dataset
  frontend exists in the current baseline. A partial JSON-based dataset
  workspace existed in `WorkspacePanels.tsx` at `a54e13d` and was intentionally
  removed by `106c75a` while narrowing the repository to the evidence-pinned
  baseline; any future dataset UI is a new, separately-ticketed feature.
- Closed #147's Phase 2 layering gap: pure risk coverage and stock-classification
  policies now live under `app/domain/risk/`, while
  `evaluate_inventory()` lives under `app/application/risk/` and consumes
  `InventoryReadModel` DTOs from the established `InventoryReadPort`. Public
  risk contracts and the isolated `baseline-rules-1` fallback are unchanged.
- Closed #129 as descoped: no `/api/v1/admin` surface, users/roles management
  API, or admin web panel exists to migrate. Corrected README claims after a
  full OpenAPI and `apps/web/features` inventory pass; the prior admin wording
  survived one documentation correction because it was not checked against the
  actual route/feature inventory.
- Started Ticket #130 on `issue/130-migrate-risk-alerts`: moved risk and alert
  reads, counts, prioritization, history, transitions, and evaluation behind
  the generated TypeScript SDK. Verified the migrated inventory adapter feeds
  the existing risk-alert map shape and reran the #137 baseline.
- Started Ticket #131 on `issue/131-migrate-inventory`: moved inventory
  listing, optimistic updates, conflict errors, and history/provenance reads
  behind the generated TypeScript SDK. Preserved the shared `InventoryItem`
  shape consumed by risk-alert maps, added mocked adapter tests including 409
  handling, and reran the #137 Playwright baseline.
- Started Ticket #132 on `issue/132-migrate-catalog`: moved medicine and
  health-center reads and catalog name resolution behind the generated
  TypeScript SDK while preserving the existing filter-bar interface and
  parent-owned auth/header sharing. Added mocked catalog SDK integration tests.
- Started Ticket #133 on `issue/133-migrate-auth`: moved the login transport
  behind the generated TypeScript SDK while preserving the parent-owned token
  state and callback sharing boundary established by #137. Added mocked SDK
  integration tests for successful and rejected authentication.
- Started Ticket #139 on `issue/139-fix-documentation-correctness` from a
  pre-existing uncommitted draft found in the `main` worktree. The draft was
  audited and completed: documentation navigation, manifest, test catalog, and
  stale current-state claims are now verified against the repository tree and
  current test evidence. The DOC-003 advisory baseline is being reviewed explicitly; accepted boundary terms remain documented rather than suppressed.
- Started Ticket #137 on `issue/137-decompose-inventory-panel`: added an
  8-test Playwright equivalence baseline before extracting auth, catalog,
  inventory, and risk/alerts components under `apps/web/features/`. Existing
  fetch/transport behavior remains in the parent orchestration and unchanged.
- Started Ticket #134 on `issue/134-generate-ts-sdk`: added the canonical
  FastAPI OpenAPI export, generated `packages/ts-sdk` with
  `openapi-typescript`/`openapi-fetch`, and added a Turbo plus GitHub Actions
  drift gate. `apps/web` fetch paths remain unchanged.
- Added the Phase 0 `MIGRATION_PLAN.md` with a dependency-ordered, provisional
  Ticket map for the swarm refactor.
- Added the missing `docs/quality/evidence-register.md` and recorded the audit
  result, including the current documentation-gate failure and its limitations.
- Confirmed that the current GitHub issue inventory does not match the tracker
  counts documented in `README.md`; no Ticket or implementation status was
  fabricated.
- Created Phase 1–7 GitHub milestones `#16`–`#22` and Phase 1 Tickets `#105`–`#108`;
  no implementation branch has been started.
- Created deferred documentation Ticket `#109` (`DOC-003`) under Milestone #22;
  its advisory findings remain explicitly tracked until this review is complete.
- Started Ticket #105 on `issue/105-root-uv-workspace`: added root uv workspace
  scaffolding and lockfile while preserving the existing `apps/api` workflow.
- Created Phase 2 backlog Ticket #111 (`TYPE-001`) covering all 35 pre-existing
  mypy errors; no business-logic typing changes were added to PR #110.
- Started Ticket #106 on `issue/106-bun-workspace-root`: added root Bun
  workspace metadata and compatibility script delegation without moving web
  application logic.
- Started Ticket #107 on `issue/107-turborepo-orchestration`: added explicit
  Turbo tasks for the Bun web package and uv-managed API commands without
  touching TYPE-001 or pre-commit work.
- Started Ticket #108 on `issue/108-precommit-quality-hooks`: added local
  blocking hooks for Ruff, mypy, ESLint, Prettier, and gitleaks.
- Started Ticket #115 on `issue/115-auth-bounded-context`: extracted auth into
  domain/application/infrastructure layers with a thin router and preserved
  compatibility exports for unchanged modules.
- Started Ticket #116 on `issue/116-catalog-bounded-context`: extracted catalog
  queries into domain/application/infrastructure layers with application tests
  and preserved the existing `/api/v1/catalog` routes.
- Started Ticket #117 on `issue/117-inventory-bounded-context`: extracted
  inventory reads, writes, authorization context, and history routes into
  domain/application/infrastructure layers while preserving append-only history.
- Started Ticket #123 on `issue/123-inventory-port-stabilization`: defined
  inventory cross-context write/read/join ports and adapter contract tests without
  modifying datasets.py or risk.py.
- Started Ticket #118 on `issue/118-datasets-bounded-context`: migrated
  dataset inventory writes through `InventoryWritePort` and added real-path
  append-only/version-conflict tests.
- Started Ticket #119 on `issue/119-risk-alerts-bounded-context`: migrated risk
  evaluation, prediction, and alert inventory access through `InventoryReadPort`
  while preserving the deterministic baseline fallback.

- Closed Phase 2 backend layering functionally after merging Tickets #115–#119
  and #123 in PRs #120, #121, #122, #124, #125, and #126: **195 API tests +
  5 web tests**, **92% coverage**, and mypy reduced from **35 to 12 errors**.
  All 23 layering-deferred errors were resolved across the five Tickets with
  **0 regressions introduced**; the remaining 12 TYPE-001 findings are the
  original design-decision and trivial candidates.

- Started Ticket #127 / TYPE-002 on `issue/type-002-close-mypy-debt`: fixed
  the remaining 12 TYPE-001 mypy findings across worker, ML pipeline, jobs API,
  model registry, and security hardening; mypy and root typecheck now pass with
  zero errors and no new suppressions.
