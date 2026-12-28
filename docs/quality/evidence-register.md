# Evidence Register

**Status:** Active
**Owner:** Project maintainer
**Date:** 2026-12-27
**Scope:** Reproducible repository evidence and limitations
**Verification:** Every entry identifies the revision, command, inputs, result,
and boundary of the claim.

Evidence in this register is not evidence of clinical validity, production
readiness, institutional approval, external security assurance, or SALMI
compatibility.

## Entries

### EV-2026-12-28-007 — #109 documentation advisory cleanup

- **Issue:** #109 / DOC-003 under Milestone #22 "Phase 7 — Documentation and
  evidence sync"; branch `issue/109-doc-advisory-cleanup`.
- **Baseline:** `node scripts/check-docs.mjs enforce` reported **69** advisory
  findings: 59 scope-token, 5 research-source, and 5 tracker-vocabulary
  findings.
- **Corrections:** five facility terms were rewritten with synthetic-safe
  wording; five incidental research-source matches were rewritten where they
  meant role mapping, checker history, or a non-training sequence.
- **Residual disposition:** the check now reports **59** findings: 54
  intentional scope-boundary matches and 5 external tracker-vocabulary matches.
  The scope matches describe synthetic-data, external-system, and
  non-production boundaries. The tracker matches are labels for
  information-needed, out-of-scope, review, and done states, not artifact
  lifecycle claims.
- **Verification:** no checker rule was weakened and no finding was deleted.
  `node scripts/check-docs.mjs enforce` completes with no blocking findings;
  the residual advisory count and reasons are recorded here and in the
  documentation audit.

### EV-2026-12-28-006 — #166 release workflow

- **Issue:** #166 under Milestone #21 "Phase 6 — Quality, security and
  observability", priority P2; branch `issue/166-release-workflow`.
- **Registry evidence:** repository API confirms public visibility and enabled
  Actions. The publish job requests `packages: write` and targets the three
  repository-owned GHCR images documented in `docs/architecture/release-workflow.md`.
- **Version evidence:** `VERSION` is `0.1.0`, the DeepPharma-native SemVer
  baseline. Main pushes use the current VERSION plus SHA, while `v*` pushes
  preserve the exact Git tag plus SHA.
- **Human-review evidence:** PRs call #156's opt-in local API with typed PR
  metadata and post the returned draft as a comment. The workflow cannot write
  `VERSION` or `CHANGELOG.md`; a maintainer must apply approved changes in a
  reviewed commit.
- **Provenance evidence:** container builds enable BuildKit provenance and SBOM
  output and publish attestations with `actions/attest-build-provenance`.
- **Branch-protection decision:** publication is informational, not a required
  context, because it runs only on `main`/tag pushes rather than every PR.

### EV-2026-12-28-005 — #167 Compose E2E and contract-test infrastructure

- **Issue:** #167 under Milestone #21 "Phase 6 — Quality, security and
  observability", priority P2; branch `issue/167-e2e-local-and-ci`.
- **Scope:** standard `infra/docker/docker-compose.yml` starts disposable
  PostgreSQL, `apps/api`, `apps/agents`, and standalone `apps/web` services.
  The same file is used by local development and GitHub Actions.
- **Local runtime evidence:** Kiri `0.3.2` is installed; no named `kiri` Docker
  context exists, while the active default context uses
  `unix:///run/kiri/docker.sock`. The local stack was run through standard
  `docker compose` against that Kiri-backed socket.
- **Contract evidence:** `infra/docker/contract_test.py` validates required
  paths from the checked API and agents OpenAPI artifacts, then probes the
  deployed API, agents, and web services.
- **E2E evidence:** the existing Playwright suite passed 8/8 tests against the
  already-running Compose web container; the CI workflow uses standard Docker
  on GitHub-hosted runners and runs the same contract probe and suite.
- **Boundary:** the PostgreSQL credentials and API secret are disposable local
  test values only; no production deployment, Kiri dependency in CI, or
  external-service integration is claimed.

### EV-2026-12-28-156 — #156 release-notes drafting agent

- **Branch:** `issue/156-release-notes-agent`
- **Graph:** a fresh typed LangGraph graph accepts caller-supplied
  `PullRequestMetadata` and returns one copy/paste plain-text draft. Its tool
  registry contains exactly `draft_changelog_entry(text)`, which only returns
  text.
- **Safety boundary:** the graph has no filesystem, process, shell, Git,
  GitHub, commit, branch, pull-request, merge, release, or write capability.
  The route is disabled by default with `RELEASE_NOTES_AGENT_ENABLED`; the
  application omits the route from registration and OpenAPI when the flag is
  unset or false, while enabling it registers the route and still only returns
  a proposal.
- **Review behavior:** missing description, files, linked issue, failed checks,
  or conflicting status produces `REVIEW NEEDED`. The agent does not invent
  evidence and preserves typed trace/correlation IDs in the draft.
- **API:** `POST /api/v1/agents/release-notes` accepts typed metadata and
  returns `text/plain` when enabled; the checked agents OpenAPI artifact is
  generated from the explicitly enabled contract and covers the route.
- **Verification:** release-notes unit/API tests prove the sole tool, input
  typing, no input mutation, review flags, disabled-app OpenAPI path absence
  for unset/false configuration, enabled-app path presence, 404 behavior, and
  plain-text output. Agents lint, mypy, build, and OpenAPI drift checks are
  required before merge.
- **Boundary:** the graph does not write `CHANGELOG.md` or this register;
  human approval and an external documentation workflow remain mandatory.

### EV-2026-12-28-154 — #154 dataset validation assistant pilot

- **Branch:** `issue/154-dataset-validation-assistant`
- **Graph:** a fresh typed LangGraph `StateGraph` per invocation with explicit
  proposal, validation, and summary nodes. The first invocation is
  proposal-only, makes no transport call, and stores the payload/key under a
  unique UUID for five minutes. The only graph write operation,
  `POST /api/v1/datasets/validate`, is reached through `packages/py-core` only
  after a separate invocation supplies a matching `proposal_id` and
  `approval=true`.
- **Idempotency:** the agent request requires `idempotency_key`; the API
  endpoint already requires the corresponding `Idempotency-Key` header. This
  prevents an approved write retry from creating duplicate persisted dataset
  records.
- **Human-in-the-loop boundary:** the first response has
  `actionStatus=PROPOSED` and explicitly says that nothing was persisted. A
  valid matching approval is required before validation persists an auditable
  dataset result and row-level errors. Unknown, expired, or payload/key
  mismatches are rejected without persistence; approved validation still does
  not mutate inventory on rejection. The graph always requires human review,
  including valid results, because accepting source data is not an autonomous
  operational inventory decision.
- **Tracing integration:** the API integration test invokes the real graph
  against the real API FastAPI application through `packages/py-core` and
  verifies the supplied trace and correlation IDs reach the API result.
- **Verification:** mocked graph tests prove proposal and invalid approval make
  zero calls, expiry, and atomic single-use claiming; valid matching approval
  makes exactly one persisting call. The real API graph integration test proves
  the same before/after behavior and correlated tracing. The checked agents
  OpenAPI artifact covers the proposal and approval contract.
- **Boundary:** UI, #156, and Phase 5 were not changed.

### EV-2026-12-28-155 — #155 risk triage assistant pilot

- **Branch:** `issue/155-risk-triage-assistant`
- **Graph:** a fresh typed LangGraph `StateGraph` per invocation with explicit
  fetch, prioritize, and summarize nodes. No global mutable run state exists.
- **Read-only boundary:** the only declared operations are
  `GET /api/v1/predictions` and `GET /api/v1/alerts`, both through
  `packages/py-core`. `MUTATING_OPERATIONS` is an empty set and the graph
  exposes no tool registry or write-capable node.
- **API:** `POST /api/v1/agents/risk-triage` requires bearer authentication,
  returns typed prioritized alerts and a deterministic human-review summary,
  and marks `read_only=true` and `human_review_required=true`.
- **Tracing integration:** `apps/api/tests/test_risk_triage_integration.py`
  invokes the real agents route against the real API FastAPI application
  through the #152 client. It verifies exactly two API calls, identical
  `X-Trace-Id` / `X-Correlation-Id` response values, and one OpenTelemetry
  trace across the agents span and both outbound client spans.
- **Client adjustment:** the graph required no adjustment to #152's
  predictions/alerts interface. It passes the existing `RequestContext`
  unchanged to both typed read methods. The only addition on this branch is
  the `deeppharma-py-core` workspace dependency so the agents service imports
  the existing package normally.
- **Verification:** agents 6 tests passed; the real graph integration test
  passed; agents Ruff and mypy passed. The generated agents OpenAPI artifact
  includes the risk-triage route and remains covered by the existing drift
  check.
- **Boundary:** #154 and #156 were not started.

### EV-2026-12-28-153 — #153 agents observability wiring

- **Branch:** `issue/153-observability-wiring`
- **Header contract:** `apps/agents` consumes and returns the existing
  `X-Trace-Id` and `X-Correlation-Id` values. Missing values are generated at
  the agents boundary; no parallel header convention is introduced.
- **Structured events:** agents request-start and request-complete events
  include `trace_id`, `correlation_id`, service, event, and status fields.
  The API request middleware records the same values and returns the same
  headers.
- **OpenTelemetry:** agents request spans and #152 outbound API request spans
  use the active OTel context as one trace and attach the established
  DeepPharma IDs as span attributes. OTel is instrumentation, not a replacement
  for the existing header/correlation scheme.
- **End-to-end verification:** `apps/api/tests/test_agents_observability.py`
  sends a request to the real agents FastAPI app. Its handler calls the real
  API FastAPI app through `packages/py-core`. The test verifies identical
  `X-Trace-Id` and `X-Correlation-Id` at both service boundaries, the API
  structured log event, and equal OTel trace IDs for the agents and outbound
  client spans.
- **Verification:** the cross-service observability test passed; agents/API
  Ruff and mypy passed; py-core tests, 94% coverage, Ruff, and mypy passed.
- **Boundary:** no graph implementation or #155 work was started.

### EV-2026-12-28-152 — #152 shared typed Python client

- **Branch:** `issue/152-shared-typed-python-client`
- **Scope:** `packages/py-core` is a uv workspace member providing the shared
  synchronous typed transport for `apps/api` and future `apps/agents` callers.
  It contains no graph-specific logic or direct database access.
- **Typed surfaces:** bearer-token login, predictions, alerts, dataset
  validation, and agents health. Pydantic models cover the checked API
  response shapes.
- **Contract validation:** `tests/test_contract.py` asserts required paths and
  schemas in `packages/ts-sdk/openapi.json` and
  `packages/agents-contract/openapi.json`.
- **Auth and tracing:** `login()` uses the existing form-encoded
  `/api/v1/token` contract and stores the returned bearer token. Every request
  carries `X-Trace-Id` and `X-Correlation-Id`, using caller-provided
  `RequestContext` values or generated UUIDs.
- **Retry safety:** bounded retries cover transient transport/status failures
  for reads. Writes retry only when an `Idempotency-Key` is supplied, and the
  key is forwarded unchanged.
- **Verification:** 8 `py-core` tests passed with 94% package coverage; Ruff
  and mypy passed. Root scripts `py-core:test`, `py-core:lint`, and
  `py-core:typecheck` are available for repeatable verification.
- **Pilot readiness:** the interface already covers #155's read-only
  predictions/alerts calls and preserves the risk API's auth and trace
  boundaries. No adjustment is anticipated for #155 unless its reviewed
  endpoint contract adds fields beyond the current OpenAPI models.

### EV-2026-12-28-151 — #151 agents service scaffolding

- **Branch:** `issue/151-agents-service-scaffolding`
- **Scope:** independent `apps/agents` uv workspace member with a minimal
  versioned service boundary; no LangGraph graphs or shared client.
- **Routes:** `GET /api/v1/agents/health` returns `{"status":"ok"}`;
  `GET /api/v1/agents/ready` returns `{"status":"ready"}`.
- **Contract:** `apps/agents/scripts/export_openapi.py` generates
  `packages/agents-contract/openapi.json`; `agents-sdk:check` runs the same
  generated-artifact drift check pattern used by #134.
- **Root orchestration:** `turbo run build` exercised all three application
  targets in one command: `//:api:build`, `//:agents:build`, and
  `deeppharma-web:build`. Root lint, test, and typecheck tasks likewise include
  the agents target.
- **Verification:** API **197 passed** at **92% coverage**; agents **2 passed**;
  web **15 passed**; SDK **2 passed**; lint, typecheck, build, and agents
  contract drift checks passed. Mypy passed for API and agents with 0 errors.
- **Boundary:** no graph, tool node, filesystem/Git capability, shared API
  client, mutation path, or external integration was introduced.

### EV-2026-12-28-135 — #135 dataset frontend audit and descope

- **Disposition:** #135 closed after a current-tree and Git-history audit; no
  dataset frontend exists in the current baseline.
- **Current web inventory:** `apps/web/app` has no dataset route, and
  `apps/web/features` contains only `auth`, `catalog`, `inventory`,
  `risk-alerts`, and `shared`. No current code calls the dataset API or
  provides upload, validation-result, or row-level error-review UI.
- **API boundary:** the backend and generated OpenAPI still expose
  `GET/POST /api/v1/datasets` and `POST /api/v1/datasets/validate`; this is a
  frontend absence finding, not an API absence claim.
- **History:** a partial prototype existed in
  `apps/web/app/WorkspacePanels.tsx` at `a54e13d`
  (`feat(platform): add reproducible promotion runtime`). It listed datasets
  and submitted JSON records to `/api/v1/datasets/validate`, but had no file
  upload or dedicated row-level error review. Commit `106c75a`
  (`fix(issue-59): narrow the baseline evidence slice`) intentionally removed
  that workspace and related frontend surfaces.
- **Future disposition:** #135 was not a migration of current frontend code.
  Any future dataset UI must be a new, separately-ticketed feature with its
  own SDK migration and E2E acceptance coverage.

### EV-2026-12-28-147 — #147 risk coverage layering

- **Branch:** `issue/147-layer-risk-coverage`
- **Scope:** close the Phase 2 layering gap surfaced by #145/#146 by moving
  `calculate_coverage()` into `app/domain/risk/` and `evaluate_inventory()` into
  `app/application/risk/`.
- **Boundary:** the domain policies are pure and side-effect-free.
  `evaluate_inventory()` accepts the stable `InventoryReadModel` DTO supplied by
  `InventoryReadPort`, maps missing coverage to `INDETERMINADO`, and owns
  prediction/alert persistence.
- **Fallback isolation:** `baseline-rules-1` remains the deterministic
  stock-classification policy. No fallback semantics, public API path, request
  shape, response shape, or risk vocabulary changed.
- **Tests:** existing ADR-057 coverage tests and
  `test_risk_cu03_cu04.py` remain behavior-compatible; dedicated domain tests
  exercise the pure coverage function directly.
- **Definition of Done:** **197 API tests passed** at **92% coverage**, 15 web
  tests and 2 SDK tests passed, mypy reported 0 errors, and the documentation
  check retained the existing 60 advisory findings with no new correctness
  findings.
- **Disposition:** closes the residual #145/#146 maintainer-confirmation note;
  Phase 2 risk layering is complete after this Ticket.

### EV-2026-12-27-129 — #129 admin descope and README correction

- **Branch:** `issue/129-close-admin-descope`
- **Disposition:** #129 closed as descoped; no admin users/roles migration is
  possible because no such implementation exists in the repository.
- **Route inventory:** the generated OpenAPI schema contains no `/api/v1/admin`
  path and no users/roles management operation. Current API paths were
  cross-checked directly against `packages/ts-sdk/openapi.json`.
- **Web inventory:** `apps/web/features` contains only `auth`, `catalog`,
  `inventory`, `risk-alerts`, and `shared`; no admin/users/roles panel exists.
- **History:** no Git history entry contains an `/api/v1/admin` implementation
  or a users/roles panel removal. The original README wording dates to
  `d7eb2ac`; `a7f1fae` partially corrected it, but the remaining
  administrative-surface wording was not checked against the route/feature
  inventory.
- **README verification:** the full “What exists today”, incomplete-capability,
  API-surface, and latest-evidence sections were compared with the current
  OpenAPI paths and web feature folders. Additional stale claims corrected:
  30-day/`INDETERMINATE` risk handling was already implemented; idempotent
  simulated notification intent exists while external delivery/retry does not;
  risk/alerts web features exist; and the web evidence count is **15 tests**, not 5. The API table now lists the current public path groups and explicitly
  excludes `/api/v1/admin`.
- **Quality evidence:** the correction is documentation-only and will be
  verified with the full repository Definition of Done. No auth, catalog,
  inventory, or risk-alert implementation files were modified.
- **Root cause:** a documentation claim survived one prior correction pass
  because the pass corrected its wording without re-running a complete
  route-to-feature inventory against the actual implementation.
- **Phase 3 disposition:** #134 SDK generation, #137 decomposition, and domain
  migrations #133, #132, #131, and #130 remain complete; #129 is explicitly
  descoped rather than forced into a nonexistent feature.

### EV-2026-12-27-130 — Ticket #130 Risk and alerts frontend SDK migration

- **Branch:** `issue/130-migrate-risk-alerts`
- **Scope:** move risk/alert reads, prediction loading, alert counts,
  prioritization, history, transitions, and evaluation behind
  `features/risk-alerts/risk-alerts-client.ts`.
- **Transport:** the client uses generated SDK operations for alerts,
  predictions, alert history, alert PATCH transitions, and risk evaluation;
  existing bearer-token and abort-signal ownership remains in `InventoryPanel`.
- **Inventory boundary verification:** a web integration test calls the actual
  migrated `loadInventory` adapter from #131, builds the same
  `Map<number, InventoryItem>` consumed by risk-alerts, and runs the risk view
  against it. It confirms the consumed `id`, `medicamento_id`,
  `centro_salud_id`, and `estado` values match without a shape conversion at
  the risk boundary.
- **Risk view:** the adapter owns the derived visible alerts, visible
  predictions, category counts, and medium-alert fallback data used by
  `RiskSummaryChart` and `RiskAlertsFeature`; ordering remains
  `CRITICA → MEDIA → BAJA → INDETERMINADO`.
- **Transition boundary:** the existing canonical transition list, review
  message, correlation ID, persisted-history verification, and no-`REVISADA`
  UX remain unchanged. Dedicated mocked tests cover `NUEVA → RECONOCIDA`,
  transition payloads, and audit history.
- **Orchestration boundary:** `InventoryPanel.tsx` was touched only to replace
  risk/prediction/evaluation/history/transition transport calls and to consume
  the risk view derivation. Auth, catalog, inventory transport, shared maps,
  filter state, and feature callbacks remain parent-owned.
- **Unit evidence:** **15 web tests passed**, including actual inventory-to-risk
  map verification and transition/history coverage. API tests passed
  **195 tests at 92% coverage**.
- **Integration evidence:** the #137 Playwright risk/alerts baseline passed
  **8/8**, including prediction/alert rendering, counts, prioritized alerts,
  detail/history, and a canonical transition.
- **Quality gates:** SDK drift check, full lint, full typecheck, production
  build, and documentation check passed. The documentation check remained at
  **60 advisory findings** with no correctness findings.
- **Phase 3 completion:** auth (#133), catalog (#132), inventory (#131), and
  risk/alerts (#130) frontend domain migrations are complete. #129 admin and
  later phases remain unstarted.
- **Limitations:** local fixture-backed checks demonstrate repository behavior
  only; they do not establish clinical validity, production readiness, or
  external API compatibility.

### EV-2026-12-27-131 — Ticket #131 Inventory frontend SDK migration

- **Branch:** `issue/131-migrate-inventory`
- **Scope:** move inventory listing, optimistic updates, 409 conflict handling,
  and inventory history/provenance reads behind
  `features/inventory/inventory-client.ts`.
- **Transport:** `loadInventory`, `updateInventory`, and
  `loadInventoryHistory` use the generated SDK operations for
  `/api/v1/inventory` and `/api/v1/inventory/{inventory_id}/history`, with the
  existing bearer token and abort signals supplied by `InventoryPanel`.
- **Shared data boundary:** migrating transport does **not** change the data
  shape consumed by risk-alerts. The adapter normalizes generated
  `InventoryRead` and `InventoryHistoryRead` responses into the existing
  `InventoryItem` and `InventoryHistoryItem` types before state is set.
  `inventoryById` remains `Map<number, InventoryItem>` with the same
  `id`, `medicamento_id`, `centro_salud_id`, `estado`, `version`, and
  provenance fields used by `RiskAlertsFeature`; no risk-alert implementation
  files were modified.
- **Orchestration boundary:** `InventoryPanel.tsx` was touched only to replace
  the inventory list, update, and history fetch calls with adapter calls.
  Shared filter state, alert/prediction loading, risk-alert maps, callbacks,
  409 UX, and `InventoryFeature` props remain parent-owned and unchanged.
- **Conflict evidence:** a dedicated mocked SDK test preserves HTTP 409 status,
  API message, and trace ID; the existing UI message still reloads the
  dashboard and asks the user to review the current stock.
- **Unit evidence:** **12 web tests passed**, including adapter endpoint,
  bearer-header, typed-shape, optimistic-version, provenance-history, and 409
  tests. API tests passed **195 tests at 92% coverage**.
- **Integration evidence:** the #137 Playwright inventory baseline passed
  **8/8**, including medicine and center filtering and the 409 conflict
  workflow. The filter assertion was corrected to expect the valid SDK URL
  query separator (`?`).
- **Quality gates:** SDK drift check, full lint, full typecheck, production
  build, and documentation check passed. The documentation check reported no
  correctness findings and retained **60 advisory findings**.
- **Limitations:** local fixture-backed checks demonstrate repository behavior
  only; they do not establish clinical validity, production readiness, or
  external API compatibility.

### EV-2026-12-27-132 — Ticket #132 Catalog frontend SDK migration

- **Branch:** `issue/132-migrate-catalog`
- **Scope:** move medicine and facility listing, applied catalog-name
  resolution, and catalog transport behind `features/catalog/catalog-client.ts`;
  no auth, inventory, or risk-alert feature implementation files were modified.
- **Transport:** `loadCatalog` uses generated SDK `GET` operations for
  `/api/v1/catalog/medicamentos` and `/api/v1/catalog/centros-salud`, preserving
  the existing bearer token and abort signal supplied by `InventoryPanel`.
- **Filter boundary:** `CatalogFilterBar` props and callbacks remain unchanged.
  The parent still owns dashboard filter state and inventory query callbacks;
  the catalog adapter only supplies catalog data and name resolution.
- **Unit evidence:** mocked SDK integration tests verify both typed catalog
  responses, both endpoint paths, bearer-header propagation, and selected-name
  resolution; **9 web unit tests passed** across catalog, auth, and contract
  suites.
- **Integration evidence:** the unchanged #137 Playwright baseline passed
  **8/8**, including the medicine/facility filter workflow. API tests
  passed **195 tests at 92% coverage**.
- **Quality gates:** SDK drift check, web lint, full typecheck, production
  build, and documentation check passed. The documentation check retained the
  existing **58 advisory findings** with no correctness findings.
- **Boundary:** inventory and risk-alert implementation folders were not
  changed; their existing catalog data props and callbacks remain intact.
- **Limitations:** local fixture-backed checks demonstrate repository behavior
  only; they do not establish clinical validity, production readiness, or
  external API compatibility.

### OBS-2026-12-27 — Host activity attribution note

- **Observation:** `/var/log/auth.log` records a passwordless `sudo` failure
  on 2026-12-23 at 00:44:44 for `apt-get update`, followed by successful
  `apt-get update` and `apt-get install -y libnspr4 libnss3` commands from
  `pts/2` about 36 seconds later.
- **Attribution boundary:** the command sequence is consistent with routine
  browser/setup dependency installation, but the available session records do
  not prove that the failed attempt came from this OpenCode session. It is
  therefore retained as a minor open host observation, not treated as evidence
  of external interference or as a blocking issue.

### EV-2026-12-27-133 — Ticket #133 Auth frontend SDK migration

- **Branch:** `issue/133-migrate-auth`
- **Scope:** replace the handwritten login request with the generated
  `@deeppharma/ts-sdk` client; no catalog, inventory, or risk-alert feature
  implementation files were modified.
- **Transport:** `features/auth/auth-client.ts` calls the generated
  `POST /api/v1/token` operation with the schema-required URL-encoded body and
  returns only the access token to the existing parent callback.
- **Sharing preserved:** `InventoryPanel.tsx` remains the owner of the local
  React `token` state. Its derived bearer headers and callback closures remain
  the existing sharing mechanism for all decomposed feature components; no
  context, global store, persistence layer, JWT-claim decoder, or refresh
  mechanism was introduced because none existed in the migrated scope.
- **Unit evidence:** mocked SDK transport tests cover successful login,
  URL-encoded request construction, and invalid credentials with a 401
  rejection; **7 web unit tests passed** across the auth and existing contract
  suites.
- **Integration evidence:** the unchanged Playwright baseline passed **8/8**,
  including the authorized login flow and authentication failure behavior.
  API tests passed **195 tests at 92% coverage**.
- **Quality gates:** SDK drift check, web lint, full typecheck, and production
  build passed. Documentation check retained the existing **58 advisory
  findings** with no correctness findings.
- **Boundary:** the current API exposes no refresh operation and the previous
  frontend had no token storage or JWT scope-derived gating; this Ticket did
  not invent those behaviors or reach into SDK internals.
- **Limitations:** local checks demonstrate repository and fixture-backed
  behavioral compatibility only; they do not establish clinical validity,
  production readiness, or external identity-provider compatibility.

### EV-2026-12-27-139 — Ticket #139 documentation correctness

- **Branch:** `issue/139-fix-documentation-correctness`
- **Origin:** the branch was created from `main` while `main` contained an
  uncommitted documentation draft. The draft's origin could not be identified
  from Git metadata; it is explicitly treated as candidate work, not prior
  evidence.
- **Scope:** complete and verify the 11 broken-link repairs, restore the
  documentation manifest, validate the CP test catalog, and correct stale
  current-state claims.
- **History review:** the removed targets were deleted in the documentation
  purge commit `e68086d` or were never recreated. Active replacements point to
  maintained content: the manifest, tutorials index, tracker design, migration
  plan, and the restored scenario-derived test catalog. Obsolete agent examples
  and legacy governance/release artifacts remain removed rather than being
  recreated as placeholders.
- **Manifest:** regenerated from the current `docs/` tree excluding
  `docs/_local-books/`; it contains **140 files**, including
  `docs/architecture/web-feature-boundaries.md`.
- **Test catalog:** contains **87 unique `CP-*` IDs**, exactly matching the
  87 scenario references for `CU-01` through `CU-19` in
  `docs/requirements/scenario-catalog.md`.
- **Current-state verification:** migrations `018_model_registry.py`,
  `019_drift_observations.py`, and the current head `020_access_denied_events.py`
  exist; the current test run records **195 API tests at 92% coverage**, **5 web
  unit tests**, and **8 Playwright tests**.
- **Documentation gate:** `npm run docs:check` reports **0 broken-link or
  manifest findings** and the unchanged **58 advisory findings**: 50 scope,
  3 research, and 5 status-vocabulary findings.
- **Test-runner review:** repository history shows #118 is the datasets
  bounded-context Ticket and PR #114 is pre-commit quality hooks, not a
  conflicting web test-runner implementation. The Bun config is therefore
  retained as a targeted discovery guard, while `test:e2e` remains a
  backwards-compatible alias for the root `e2e` command.
- **Limitations:** local checks do not establish clinical validity, production
  readiness, external security assurance, or compatibility with external
  organizations.

### EV-2026-12-27-137 — Ticket #137 InventoryPanel decomposition

- **Branch:** `issue/137-decompose-inventory-panel`
- **Scope:** Playwright equivalence coverage and structural extraction of auth,
  catalog, inventory, and risk/alerts UI; no ts-sdk migration.
- **Baseline:** the expanded Playwright suite was committed before component
  changes and passed **8/8** against the original `InventoryPanel.tsx`.
- **Change:** extracted `AuthPanel`, `CatalogFilterBar`, `InventoryFeature`,
  `RiskAlertsFeature`, and `RiskSummaryChart` under `apps/web/features/`;
  documented their props and residual composition coupling in
  `docs/architecture/web-feature-boundaries.md`.
- **Transport boundary:** existing fetch URLs, request methods, headers,
  abort controllers, loading/error handling, and mutation behavior remain in
  `InventoryPanel.tsx`; no `packages/ts-sdk` import was added.
- **After extraction:** the same **8/8** Playwright tests passed without
  behavior-specific assertion changes. Web unit tests, lint, typecheck, and
  production build passed.
- **Residual coupling:** parent-owned token, dashboard `Promise.all`, shared
  loading/error state, filter state, abort controllers, page layout, and
  catalog/inventory lookup maps passed to risk-alerts remain intentionally
  shared to preserve current transport and observable behavior.
- **Status:** implementation evidence recorded; PR review is pending.
- **Limitations:** local fixture-backed browser evidence demonstrates
  equivalence of the current UI behavior only. It does not validate clinical
  interpretation, production readiness, or external API compatibility.

### EV-2026-12-27-134 — Ticket #134 TypeScript SDK generation

- **Branch:** `issue/134-generate-ts-sdk`
- **Scope:** OpenAPI export, generated TypeScript API types/runtime client, and
  stale-codegen verification only; no `apps/web` fetch path was modified.
- **Change:** added `apps/api/scripts/export_openapi.py`, checked in
  `packages/ts-sdk/openapi.json` and generated `src/generated.ts`, exposed
  `createApiClient`, and added `bun run ts-sdk:check`.
- **Drift mechanism:** Turbo runs `//#api:openapi`, then the SDK `generate` task,
  then executes `git diff --exit-code -- openapi.json src/generated.ts` from the
  SDK package. A changed FastAPI schema or generated output therefore fails the
  task and the `.github/workflows/sdk-drift.yml` job.
- **Commands:** `bun run ts-sdk:check`; `bun run --cwd packages/ts-sdk typecheck`;
  `bun test packages/ts-sdk/test`; `uv run pytest --cov=app
--cov-report=term-missing` from `apps/api`; `bun test test`, `bun run lint`,
  `bun run typecheck`, and `bun run build` from `apps/web`.
- **Actual:** SDK drift check passed; SDK typecheck passed; 2 SDK unit tests
  passed; API **195 passed** at **92% coverage**; web **5 unit tests passed**;
  web lint, typecheck, and production build passed.
- **Status:** implementation evidence recorded; PR review is pending.
- **Limitations:** generated contracts describe the current local FastAPI
  schema; this Ticket does not migrate any frontend consumer or prove external
  API compatibility, production readiness, or clinical validity.

### EV-2026-12-27-001 — Phase 0 swarm audit

- **Revision:** `e68086d` (`main`)
- **Environment:** local Linux checkout; GitHub repository metadata queried as
  `quantumquirkxyz`
- **Data source:** repository source/docs and GitHub issue/milestone metadata;
  no institutional data
- **Commands/steps:** repository file inventory, Git status/history inspection,
  GitHub open-issue and milestone inventory, and `npm run docs:check`
- **Expected:** establish a traceable baseline before structural migration
- **Actual:** modular monolith confirmed; no tracked CI/workspace/agents target
  layout; GitHub returned zero open issues and deleted references for #25/#28;
  `npm run docs:check` failed with 66 findings (12 broken links, one missing
  manifest, 46 institutional-token findings, 2 research-scope token findings, and 5
  status-vocabulary findings)
- **Status:** pass for audit completion; fail for the existing documentation gate
- **Limitations:** this is an audit only. It does not verify PostgreSQL runtime
  behavior, coverage, clinical validity, production readiness, or external
  integrations.
- **Related plan:** [`MIGRATION_PLAN.md`](../../MIGRATION_PLAN.md)

### EV-BASELINE-UNVERIFIED — Historical local claims

The README records 105 API tests and 7 web tests from an earlier local run, but
the API coverage value was not recorded and the referenced historical evidence
artifacts are absent from this checkout. These claims remain unverified here
until a clean run records commands, revision, environment, result, and output.

### EV-2026-12-27-002 — Current local quality commands

- **Revision:** `e68086d` plus the Phase 0 documentation files in this working
  tree
- **Environment:** Linux, Python 3.12.3, pytest 8.4.2, Bun 1.4.0, Next.js
  16.4.6
- **Data source:** synthetic/local fixtures only
- **Commands:** `uv run pytest --cov=app --cov-report=term-missing` from
  `apps/api`; `bun test`; `bun run lint`; `bun typecheck`; `bun run build` from
  `apps/web`; and `npm run docs:check` from the repository root
- **Expected:** record a reproducible current baseline without overstating
  readiness
- **Actual:** API **195 passed**, total coverage **92%**. Web lint, TypeScript,
  and production build **passed**. Web `bun test` **failed** because
  `e2e/inventory-panel.spec.ts` loads Playwright hooks under Bun's unit-test
  runner (`Playwright Test did not expect test.beforeEach() to be called here`);
  5 unit tests passed before the failure. Documentation check **failed** with
  70 findings, including the pre-existing missing links/manifest and findings
  introduced by the register's intentionally explicit boundary language.
- **Status:** partial pass; API and web static/build gates pass, web unit-test
  command and documentation gate fail
- **Limitations:** no live PostgreSQL execution, coverage threshold, CI, or
  external security scan was run by this audit.

### EV-2026-12-27-003 — Corrected web test-runner separation

- **Correction date:** 2026-12-27
- **Revision:** working tree after the Phase 0 audit
- **Environment:** Linux, Bun 1.4.0
- **Change:** added `apps/web/bunfig.toml` with `pathIgnorePatterns` for
  `e2e/**`, `**/*.e2e.*`, and `playwright/**`; renamed the dedicated Playwright
  script to `bun run e2e`. Bun unit tests remain `bun test test`.
- **Command:** `bun test` from `apps/web`
- **Expected:** Bun discovers unit tests only and never loads Playwright hooks.
- **Actual:** **5 unit tests passed**; no Playwright E2E file was discovered.
- **Status:** pass
- **Correction scope:** this entry corrects the web-test failure recorded in
  `EV-2026-12-27-002`; the original entry remains unchanged.

### EV-2026-12-27-004 — Documentation finding triage and correctness fixes

- **Scope:** triage of the original 70-finding `npm run docs:check` snapshot
  recorded during Phase 0, plus stale-claim review against the tracked source
  tree and current local test evidence.
- **Before:** 11 broken relative links, one unreadable/missing
  `docs/documentation-manifest.json`, 50 scope-token findings, 3 research-token
  findings, and 5 status-vocabulary findings (**70 total**).
- **After:** all 11 relative-link findings are fixed and the manifest now
  contains 140 current documentation files. The checker reports **58 advisory
  findings**: 50 scope-token, 3 research-token, and 5 status-vocabulary. No
  advisory finding is marked resolved.
- **Verification:** `npm run docs:check` now exits successfully because its
  blocking categories are clear; the 58 advisory findings remain visible in
  the output.

#### A. Broken links, missing files, and deleted issue references

Every resolved correctness finding has an explicit before/after below.

| Finding                                                   | Before                                                       | After                                                                                              |
| --------------------------------------------------------- | ------------------------------------------------------------ | -------------------------------------------------------------------------------------------------- |
| `docs/README.md` foundation inventory                     | Link to missing `documentation-migration-inventory.md`       | Link to the generated `documentation-manifest.json`                                                |
| `docs/engineering/README.md` governance artifact          | Link to missing `governance-evidence-baseline-provenance.md` | Removed the unavailable artifact from the active index                                             |
| `docs/guides/README.md` task directory                    | Links to missing `../how-to/` and `how-to.md`                | Link to existing `../tutorials/README.md`                                                          |
| `docs/quality/README.md` test catalog                     | Link to missing `test-catalog.md`                            | Restored `test-catalog.md` from the requirements ledger and restored the active index link         |
| `docs/quality/README.md` release evidence                 | Link to missing `release-evidence-2026-12-09.md`             | Link to existing `MIGRATION_PLAN.md`, which records current evidence and blockers                  |
| `docs/reference/agents/README.md` issue tracker           | Link to missing `issue-tracker.md`                           | Link to existing `docs/engineering/tracker-design.md`                                              |
| `docs/reference/agents/examples/README.md` PR body        | Link to missing `pr-body-good.md`                            | Removed unavailable example from the active index                                                  |
| `docs/reference/agents/examples/README.md` review plan    | Link to missing `review-fix-plan-good.md`                    | Removed unavailable example from the active index                                                  |
| `docs/reference/agents/examples/README.md` ticket example | Link to missing `ticket-good.md`                             | Removed unavailable example from the active index                                                  |
| `docs/engineering/documentation-audit.md` manifest        | Link to missing `../documentation-manifest.json`             | Added `docs/documentation-manifest.json` with 140 current entries                                  |
| `README.md` tracker frontier                              | Links to deleted GitHub issues `#25` and `#28`               | Replaced with an explicit note that the references were deleted and Ticket status must be restored |

#### B. Stale implementation claims

These were correctness issues found by comparing documentation with tracked
files and current evidence. Each correction shows the before and after.

| Document                                       | Before                                                                                                                             | After                                                                                                                                                                  |
| ---------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------- | ---------------------------------------------------------------------------------------------------------------------------------------------------------------------- |
| `README.md`                                    | Claimed “dataset workspace and administrative users/roles panels” exist in the web product                                         | States that reports/exports and administrative surfaces are API read surfaces; the web dashboard remains inventory/risk-focused, with full web route groups incomplete |
| `README.md`                                    | Listed model registry/drift as migration `012`                                                                                     | Identifies migrations `018`–`019`                                                                                                                                      |
| `README.md`                                    | Listed assigned-center scope enforcement as incomplete                                                                             | Keeps only retention/incident-response controls as incomplete; local scope enforcement remains documented as implemented                                               |
| `docs/requirements/traceability-matrix.md`     | Referenced nonexistent `apps/web/app/WorkspacePanels.tsx` and claimed verified reports/datasets/users frontend panels with 7 tests | References tracked web files and states that full dataset/reports/alerts/admin web routes are not implemented; records 5 unit tests                                    |
| `docs/requirements/traceability-matrix.md`     | Reported 105 API tests with no coverage recorded                                                                                   | Reports the current verified baseline: 195 API tests and 92% total coverage                                                                                            |
| `docs/engineering/documentation-audit.md`      | Claimed 189 files and 149 Markdown files                                                                                           | Reports the current manifest: 140 files and 104 Markdown files                                                                                                         |
| `docs/engineering/final-consistency-review.md` | Historical implementation-gap statements had no superseded marker                                                                  | Adds a historical/superseded notice pointing to the current evidence register                                                                                          |

#### C. Formatting/lint-only findings deferred

The 58 remaining findings are not marked resolved:

- 50 scope-token findings;
- 3 research-token findings;
- 5 `status-outside-vocabulary` findings.

They are advisory under `scripts/check-docs.mjs` and do not block Phase 1.
They are deferred to a dedicated documentation-vocabulary Ticket (`DOC-003`,
provisional only) because changing accepted domain vocabulary would alter
traceability and may damage the repository's scope boundaries.
No wording was changed merely to make the checker count lower.

### EV-2026-12-27-005 — GitHub Phase 1 tracker artifacts

- **Revision:** working tree containing `MIGRATION_PLAN.md`
- **Environment:** authenticated GitHub API as `quantumquirkxyz`
- **Action:** created seven phase milestones and four Phase 1 Tickets from the
  migration plan; GitHub-assigned numbers are recorded in the plan.
- **Milestones:** #16–#22, Phase 1 through Phase 7.
- **Tickets:** #105 root uv workspace, #106 root Bun workspace, #107 Turborepo
  orchestration, and #108 pre-commit quality hooks.
- **Expected:** real GitHub IDs, canonical labels, Phase 1 milestone placement,
  and no branch or implementation before artifact reporting.
- **Actual:** all four issues are open, assigned to `quantumquirkxyz`, labeled
  `status:ready`, `type:architecture`, `area:architecture`, `priority:P1`, and
  `risk:R1`; no branch or code change was started.
- **Status:** pass
- **Limitations:** the referenced canonical
  `docs/reference/agents/work-item-format.md` is absent from the checkout; issue
  bodies therefore follow the available `tracker-design.md`, README workflow,
  and migration-plan Definition of Done.

### EV-2026-12-27-006 — DOC-003 tracker artifact

- **Environment:** authenticated GitHub API as `quantumquirkxyz`
- **Action:** created DOC-003 under Milestone #22, Phase 7 — Documentation and
  evidence sync.
- **Issue:** #109 —
  https://github.com/quantumquirkxyz/DeepPharma/issues/109
- **Labels:** deferred backlog, `type:documentation`, `area:documentation`,
  `priority:P3`, and `risk:unknown`; native issue type `Task`; planning status
  `Backlog`.
- **Required triage:** exactly **58 deferred advisory findings**: **50
  scope-token**, **3 research-token**, and **5 status-vocabulary**.
- **Status:** pass; the Ticket is explicitly deferred and no branch or code
  change was started.

### EV-2026-12-27-007 — Ticket #105 root uv workspace

- **Branch:** `issue/105-root-uv-workspace`
- **Scope:** Phase 1 scaffolding only; no Python business logic was moved.
- **Change:** added root `pyproject.toml` with `apps/api` as the sole uv
  workspace member and generated root `uv.lock`; retained the existing
  `apps/api` project and lockfile as compatibility shims.
- **Commands:** `uv lock`; `UV_PROJECT_ENVIRONMENT=/tmp/opencode/deeppharma-uv-workspace uv sync --frozen`.
- **Expected:** root workspace resolves and synchronizes reproducibly without
  changing the old application layout.
- **Actual:** uv 0.11.3 resolved 48 packages; frozen root sync passed; no API
  source, route, schema, or migration files moved.
- **Verification:** root uv frozen sync passed; old `apps/api` frozen sync and
  **179 tests passed at 91% coverage**; web **5 unit tests passed**, lint,
  typecheck, and build passed; `npm run docs:check` passed its blocking gate
  with the documented 58 advisory findings; `git diff --check` passed.
- **Security checks:** gitleaks passed with no leaks; pip-audit reported no
  known vulnerabilities in the compatibility environment. The available Bun
  security scan could not run because no Bun scanner is configured. An
  `npm audit` inspection of the existing web install reported one critical and
  one low transitive development-tree vulnerability (`cross-spawn` and
  `minimatch`); no dependency was changed in this scaffolding Ticket. The
  finding is explicitly triaged to the Phase 6 security Ticket and is not a
  production-readiness claim.
- **Status:** implementation evidence recorded; PR creation is the remaining
  delivery step.

### EV-2026-12-27-015 — Ticket #117 inventory bounded context

- **Branch:** `issue/117-inventory-bounded-context`
- **Scope:** inventory extraction only; auth, catalog, datasets, and risk
  implementation files were not modified.
- **Change:** added inventory domain policy/entities, application use cases,
  infrastructure persistence adapter, and a thin `api/routers/inventory.py`;
  retained `app/inventory.py` as a compatibility router export.
- **History verification:** application-boundary tests confirm that an update
  appends a new `(stock_anterior, stock_nuevo)` record and preserves the prior
  record rather than overwriting it.
- **Coupling finding:** `datasets.py` directly reads/updates
  `InventarioActual` and `RegistroInventario`; `risk.py` directly queries and
  joins `InventarioActual` for evaluation, predictions, and alerts. Neither file
  was changed; the cross-context coupling is surfaced for a later Ticket.
- **Tests:** **188 passed** including 3 new inventory application tests; total
  coverage remains **92%**.
- **Typing:** Ruff passes. Mypy reports **25 errors**, down from 31; all six
  owned `app/inventory.py` errors are resolved without suppressions.
- **Status:** implementation evidence recorded; PR creation is the remaining
  delivery step.

### EV-2026-12-27-014 — Ticket #116 catalog bounded context

- **Branch:** `issue/116-catalog-bounded-context`
- **Scope:** catalog extraction only; auth, inventory, datasets, and risk
  implementation files were not modified.
- **Change:** added catalog domain entities, application list use cases,
  infrastructure SQLAlchemy repository, and a thin `api/routers/catalog.py`;
  retained `app/catalog.py` as a compatibility router export.
- **Authorization boundary:** catalog routes continue to require the central
  auth dependency with `inventory:read`; application use cases return no
  entries without authorized center IDs.
- **Tests:** **185 passed** including 3 new catalog application tests; total
  coverage is **92%**.
- **Typing:** Ruff passes. Mypy reports **31 errors**, down from 33; the owned
  `app/catalog.py:16,28` errors are resolved without suppressions.
- **Status:** implementation evidence recorded; PR creation is the remaining
  delivery step.

### EV-2026-12-27-013 — Ticket #115 auth bounded context

- **Branch:** `issue/115-auth-bounded-context`
- **Scope:** auth extraction only; `catalog.py`, `inventory.py`, `datasets.py`,
  and `risk.py` were not modified.
- **Change:** added auth domain entities/value objects, application
  authentication/token/scope use cases, infrastructure JWT/password/repository
  adapters, and a thin `api/routers/auth.py`; retained `app/auth.py` as a
  compatibility shim.
- **Security verification:** added application-boundary tests for role-derived
  scopes and allow/deny scope validation. Existing central FastAPI security
  dependency continues to enforce all required scopes.
- **Tests:** **182 passed** including 3 new auth application tests; total
  coverage is **92%** (above the 91% baseline).
- **Typing:** Ruff passes. Mypy reports **33 errors**, down from 35; the owned
  `app/main.py:147,176` errors are resolved and no suppression was added.
- **Status:** implementation evidence recorded; PR creation is the remaining
  delivery step.

### EV-2026-12-27-012 — Ticket #108 pre-commit quality hooks

- **Branch:** `issue/108-precommit-quality-hooks`
- **Scope:** Phase 1 quality-hook wiring only; no business logic or TYPE-001
  fixes were added.
- **Change:** added `.pre-commit-config.yaml` with local blocking hooks for
  full API Ruff, full API mypy, full web ESLint, staged-file Prettier, and
  staged-content gitleaks.
- **Expected:** local hooks are no laxer than the corresponding Turbo/quality
  commands; in particular, mypy exits non-zero on the existing 35-error
  baseline instead of being ignored.
- **Hook verification:** `pre-commit validate-config` passed. A staged-file
  `pre-commit run` passed Ruff, ESLint, Prettier, and gitleaks; mypy exited 1
  with the unchanged 35 errors in 10 files. No hook uses an exit-code override,
  `continue-on-error`, or `|| true`.
- **Full gates:** Turbo build ran both web/API tasks successfully; Turbo lint
  ran ESLint and Ruff successfully; Turbo test ran **5 web tests** and **179 API
  tests at 91% coverage**; docs check passed with 58 deferred findings;
  gitleaks and pip-audit passed; `git diff --check` passed.
- **Formatting limitation:** `pre-commit run --all-files` reports the
  repository's existing Prettier baseline in legacy files. The hook is blocking
  and passed for all #108 staged files; no unrelated formatting sweep was
  introduced.
- **Status:** implementation evidence recorded; PR creation is the remaining
  delivery step.

### EV-2026-12-27-011 — Ticket #107 Turborepo orchestration

- **Branch:** `issue/107-turborepo-orchestration`
- **Scope:** Phase 1 orchestration only; no business logic, TYPE-001, or
  pre-commit configuration was changed.
- **Change:** added root `turbo.json` tasks for web `build`, `lint`, `test`, and
  `typecheck`, plus explicit root tasks invoking uv-managed API commands.
  Added `build:all`, `lint:all`, `test:all`, and `typecheck:all` compatibility
  entry points.
- **Expected:** combined commands execute both `apps/web` and `apps/api`, not
  only the JavaScript workspace discovered by Turbo.
- **Verification:** `bun run build:all` ran two Turbo tasks
  (`deeppharma-web:build` and `//:api:build`) and both passed; `bun run
lint:all` ran both web ESLint and API Ruff and passed; `bun run test:all` ran
  the web suite (**5 passed**) and API suite (**179 passed at 91% coverage**)
  and passed. `bun install --frozen` passed.
- **Typecheck behavior:** `bun run typecheck:all` invoked both the web
  TypeScript task and uv-managed API mypy task. The web task passed; API mypy
  reported the known **35 errors in 10 files** tracked by TYPE-001, with no
  suppression or reclassification in this Ticket.
- **Security checks:** gitleaks passed with no leaks; pip-audit reported no
  known vulnerabilities in the uv compatibility environment.
- **Documentation:** `npm run docs:check` passed its blocking gate with the
  documented 58 deferred advisory findings; `git diff --check` passed.
- **Status:** orchestration evidence recorded; PR creation is the remaining
  delivery step.

### EV-2026-12-27-008 — Python static-analysis baseline for Ticket #105

- **Commands:** `uv tool run ruff check app`; `UV_PROJECT_ENVIRONMENT=/tmp/opencode/deepharma-api-compat uv run --with mypy mypy app`.
- **Actual:** Ruff passed with no findings. Mypy reported **35 pre-existing
  errors in 10 files** against the existing API source; the root workspace
  scaffolding introduced no Python source changes.
- **Status:** Ruff pass; mypy baseline failure documented and deferred to the
  backend quality/type-safety workstream. This Ticket does not suppress or
  reinterpret those findings.

### EV-2026-12-27-009 — TYPE-001 mypy triage

- **Command:** `UV_PROJECT_ENVIRONMENT=/tmp/opencode/deepharma-api-compat uv run
--with mypy mypy app`
- **Result:** **35 errors in 10 files**, unchanged from the PR #110 baseline.
- **Classification:** 3 trivial candidates (all outside #105 configuration
  scope), 9 design-decision findings, and 23 findings expected to resolve during
  Phase 2 layering.
- **Ticket:** #111 —
  https://github.com/quantumquirkxyz/DeepPharma/issues/111
- **Status:** all findings are listed in TYPE-001 acceptance criteria; no
  \`# type: ignore\` suppression or business-logic fix was added to #105.

### EV-2026-12-27-010 — Ticket #106 root Bun workspace

- **Branch:** `issue/106-bun-workspace-root`
- **Scope:** Phase 1 scaffolding only; no web business logic or package
  dependency was moved.
- **Change:** root `package.json` is private, declares `apps/web` as its Bun
  workspace member, pins the repository package manager to Bun 1.4.0, and
  delegates build, test, lint, typecheck, and E2E commands to the existing web
  package.
- **Expected:** the root workspace provides a reproducible entry point while
  preserving the current `apps/web` package and lockfile boundary.
- **Verification:** `bun install --frozen` passed; root `bun run test`
  delegated to the web suite with **5 tests passed**; root lint, typecheck, and
  build delegations passed; the API compatibility suite passed **179 tests at
  91% coverage**; `npm run docs:check` passed with 58 deferred advisory
  findings; `git diff --check` passed.
- **Security checks:** gitleaks passed with no leaks; pip-audit reported no
  known vulnerabilities in the API compatibility environment. No application
  dependency or source file changed.
- **Status:** implementation evidence recorded; PR creation is the remaining
  delivery step.

### EV-2026-12-27-016 — Ticket #123 inventory cross-context port

- **Branch:** `issue/123-inventory-port-stabilization`
- **Base:** PR #122 inventory implementation branch; #123 is additive and does
  not duplicate or modify #122's bounded-context extraction.
- **Scope:** inventory port, SQLAlchemy adapter extension, contract tests, ADR,
  and architecture documentation. `datasets.py` and `risk.py` were not modified.
- **Contract:** caller-owned transactional write upsert with caller-supplied
  `fuente`; scoped read DTO; and stable join identifiers for predictions/alerts.
- **Tests:** contract tests cover DATASET history append, version conflict,
  session reuse, scoped reads, DTO fields, and join keys.
- **Typing:** mypy remains at **25 errors**; no regression or suppression was
  introduced by the port.
- **Status:** implementation evidence recorded; PR creation is the remaining
  delivery step.

### EV-2026-12-27-017 — Ticket #118 datasets bounded context

- **Branch:** `issue/118-datasets-bounded-context`
- **Scope:** datasets migration to `InventoryWritePort`; `risk.py` was not
  modified.
- **Change:** removed direct `InventarioActual`/`RegistroInventario` imports and
  direct inventory persistence logic from `datasets.py`; dataset ingestion now
  reuses the caller-owned transaction through the port.
- **Port change:** added `InventoryExpectedVersionError` as an additive
  `#123 interface addition` so datasets preserves its existing 422 missing-version
  and 409 stale-version behavior.
- **Tests:** real dataset API-path tests verify DATASET history append and
  version conflict behavior.
- **Typing:** the five owned dataset errors are resolved; mypy reports **20
  errors** overall.
- **Status:** implementation evidence recorded; PR creation is the remaining
  delivery step.

### EV-2026-12-27-018 — Ticket #119 risk and alerts bounded context

- **Branch:** `issue/119-risk-alerts-bounded-context`
- **Scope:** risk evaluation, prediction reads, alert reads, alert updates, and
  alert history authorization through `InventoryReadPort`.
- **Change:** removed the direct `InventarioActual` import and all inventory
  joins from `risk.py`; risk queries now use stable inventory IDs returned by
  the port.
- **Port change:** none. The existing `InventoryReadModel` and
  `inventory_join_keys()` contract expressed the joins without leaking
  SQLAlchemy inventory semantics into `risk.py`.
- **Isolation:** `baseline-rules-1` remains the deterministic fallback and was
  not changed.
- **Tests:** the real risk path covers evaluation plus prediction and alert
  projections through the inventory port; the full API suite passes **195
  tests at 92% coverage**.
- **Typing:** the eight owned risk/main errors are resolved; mypy reports **12
  errors** overall.
- **Datasets:** `datasets.py` was not modified.
- **Status:** implementation evidence recorded; PR creation is the remaining
  delivery step.

### EV-2026-12-27-019 — Ticket #127 / TYPE-002 mypy debt closure

- **Issue:** #127 under Milestone #17; parent TYPE-001 is #111.
- **Branch:** `issue/type-002-close-mypy-debt`, created fresh from `main`.
- **Scope:** fixed the three trivial findings and nine design-decision findings
  in the five owned modules: `worker.py`, `ml_pipeline.py`, `jobs_api.py`,
  `model_registry.py`, and `security_hardening.py`.
- **Registry typing:** replaced the untyped registry alias with a typed
  SQLAlchemy `DeclarativeBase` sharing application metadata.
- **Session typing:** `AccessDeniedRecorder` now uses a typed SQLAlchemy
  `Session` factory with explicit optional-factory narrowing.
- **Suppressions:** no new `type: ignore` suppressions were added.
- **Typing:** mypy reports **0 errors**; `typecheck:all` exits successfully.
- **Verification:** 195 API tests + 5 web tests pass at 92% coverage; Ruff,
  build, gitleaks, pip-audit, and the documentation gate pass with the existing
  58 advisory documentation findings.
- **Status:** implementation evidence recorded; PR creation and TYPE-001 closure
  are the remaining delivery steps.

### EV-2026-12-28-001 — Ticket #163 CI security gates (CI-001 / SEC-001 remediation)

- **Issue:** #163 under Milestone #21 "Phase 6 — Quality, security and observability", priority P1.
- **Branch:** `issue/163-ci-security-gates`, created fresh from `main`.
- **Problem:** `main` had no CI-enforced security scanning and no branch protection. `gitleaks` existed only as a local pre-commit hook (bypassable); `pip-audit` and SAST were not configured anywhere; `main` was unprotected (GitHub API: "Branch not protected").
- **Scope:** CI-001 (`security.yml`, `ci.yml`) and SEC-001 (gitleaks, dependency audit, SAST) remediation.
- **Changes:**
  - `.github/workflows/security.yml`: blocking gitleaks secret scan (full history), pip-audit for `apps/api`, `apps/agents`, and `packages/py-core`, and `npm audit --audit-level high` for `apps/web` and `packages/ts-sdk`. Fails the build on leaks / high-or-critical vulnerabilities.
  - `.github/workflows/codeql.yml`: CodeQL SAST for Python and JavaScript on push/PR to main and a weekly schedule.
  - `.github/workflows/ci.yml`: consolidated lint/test/typecheck/build matrix across api/web/agents/py-core (per Part 4), absorbed alongside `sdk-drift.yml`.
- **pip-audit known limitation (apps/agents):** `deeppharma-py-core` is a local uv workspace package, not published to PyPI, so plain pip-audit cannot resolve it. The workflow exports dependencies with `--no-emit-package deeppharma-py-core` and audits all remaining published dependencies; no vulnerability is silently skipped.
- **Verification:** gitleaks reports 0 findings against current `main`; pip-audit reports no known vulnerabilities for `apps/api`, `apps/agents`, or `packages/py-core`; all workflow YAML files parse successfully.
- **Branch protection:** applied to `main` through the GitHub API with strict required status checks, no force pushes/deletions, and conversation resolution; required approval count remains 0 because the sole account cannot self-approve.
- **Status:** implementation evidence recorded; PR #164 remains open pending final GitHub Actions verification.

### EV-2026-12-28-002 — PYSEC-2026-1845 pytest remediation

- **Finding date:** 2026-12-28.
- **Advisory:** `PYSEC-2026-1845` (aliases `CVE-2025-71176`, `GHSA-6w46-j5rx-g56g`).
- **Affected dependency:** `pytest 8.4.2`, present only in the `dev` dependency groups of `apps/api`, `apps/agents`, and `packages/py-core`; it is not a production/runtime dependency.
- **Impact:** on UNIX, pytest through 9.0.2 relied on `/tmp/pytest-of-{user}` directories, allowing a local user to cause denial of service or possibly gain privileges. This does not require attacker-controlled test files; it requires local access to the host running pytest. GitHub-hosted runners are isolated and ephemeral, but shared/self-hosted runners have a higher exposure.
- **Severity/vector:** CVSS v3.1 vector `AV:L/AC:L/PR:N/UI:N/S:C/C:L/I:L/A:L`.
- **Remediation:** changed all three workspace constraints from `pytest>=8.0,<9.0` to `pytest>=9.0.3,<10.0`; `uv.lock` now resolves `pytest 9.2.0`.
- **Compatibility verification:** API **200 passed**, agents **23 passed**, py-core **8 passed** under pytest 9.2.0. `pytest-cov 6.3.0`, `langsmith 0.18.3`, and `pluggy 1.7.0` loaded successfully; no pytest 9 API-removal or collection changes were required.
- **Audit result:** corrected `pip-audit` exports report **No known vulnerabilities found**; PYSEC-2026-1845 no longer appears.

### EV-2026-12-28-003 — Ticket #171 staged synthetic ML pipeline

- **Issue:** #171 under Milestone #20 "Phase 5 — ML/data pipeline hardening",
  priority P2; branch `issue/171-consolidate-ml-pipeline`.
- **Migration boundary:** the pure orchestration/classifier from
  `apps/api/app/ml_pipeline.py` moved to `packages/py-ml/src/deeppharma_ml/pipeline.py`;
  `apps/api/app/ml_pipeline.py` remains a compatibility API route. Existing
  SQLAlchemy registry and drift persistence in `model_registry.py` and
  `drift_monitoring.py` remain API-owned adapters.
- **Stages:** independent package interfaces now cover ingestion, feature
  engineering, training, evaluation, registry publication preparation, and
  drift monitoring.
- **Data policy:** all new package tests use synthetic fixtures only. No real,
  institutional, patient, or SALMI data path was introduced.
- **Fallback boundary:** `baseline-rules-1` remains explicitly deterministic,
  approval-gated fallback behavior; no risk/fallback logic from #145/#146/#147
  was moved or modified under `app/domain/risk/` or `app/application/risk/`.
- **Verification:** package unit tests, API regression tests, Ruff, mypy, and
  full CI gates are required before PR delivery; coverage is recorded in the
  final PR evidence.

### EV-2026-12-28-004 — Ticket #168 threat model documentation

- **Issue:** #168 under Milestone #21 "Phase 6 — Quality, security and
  observability", priority P2; branch `issue/168-threat-model-doc`.
- **Scope:** documentation-only threat model for authentication/authorization,
  data at rest/in transit, app and service trust boundaries, Part 0 non-goals,
  agent safeguards, and residual risks.
- **Authorization evidence:** records the central `get_current_user` /
  `require_scope` dependency established by #115, role-derived JWT scopes,
  explicit center assignments, and the absence of an admin/role-management API.
- **Data evidence:** records SQLite/PostgreSQL-compatible persistence,
  external `SECRET_KEY` handling, repository credential rules, and the
  unclaimed nature of local HTTP/TLS deployment behavior.
- **Residual-risk evidence:** records the deliberate `enforce_admins: false`
  exception, disabled-by-default #170 promotion scaffolding, and #154/#156
  LangGraph tool-scoping and human-review safeguards.
- **Verification:** docs manifest/index, documentation check, and all 11 CI
  status contexts are required; no runtime code or API behavior changes.
