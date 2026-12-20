# DeepPharma Architecture/Design Handoff

**Artifact:** `design-deep-pharma-platform-skills-2026-12-05`  
**Status:** `approved` / `approved-for-to-tickets`  
**Owner:** `quantumquirkxyz`  
**Next consumer:** `to-tickets`  
**Fixed point:** `working-tree-fixed-point-2026-12-05`, DeepPharma plus canonical Skills bundle, RequirementsArtifact #49-#58, no code or tracker mutations.

## Decision

Use one layered modular monolith for DeepPharma: presentation, application, domain, infrastructure, data/ML internal contracts, and external adapters. Keep the canonical Skills bundle in the same conceptual scope, with `.agents/skills/` as the source and `.claude/skills/` as the compatibility view. Use one incompatible-contract cutover with verified backup, explicit downtime, post-cutover validation, and restoration rollback.

The design favors deep modules: callers use small typed seams while orchestration, authorization, idempotency, persistence, jobs, provenance, fallback, evidence and provider details stay hidden. Internal seams may be used for tests and composition but are not caller contracts.

## Seams and adapters

- **Application facade:** typed commands/queries return domain outcomes, evidence references and `traceId`; HTTP, job and test adapters consume it.
- **`/api/v1`:** OpenAPI resources, pagination/limits, structured errors and idempotency keys; FastAPI, Next.js and contract-test adapters consume it.
- **Repository/UoW:** domain reads/writes preserve provenance, version, status, timestamps and evidence; SQLite, PostgreSQL-compatible and in-memory adapters fill the seam.
- **Job execution:** submit/status/result/cancel with idempotent identity and auditable transitions; local worker, future queue and synchronous test adapters fill it.
- **Risk/evaluation:** versioned inputs, deterministic fallback, result provenance and limitations; fallback, reproducible runner and synthetic/public evaluator adapters fill it.
- **Source adapter:** validated records plus source identity and sync evidence; simulated source is in scope, future authorized SALMI is not assumed.
- **Frontend view-model:** typed loading, empty, error, stale and indeterminate states with actor/scope/evidence; Next.js and fixture adapters consume it.
- **Canonical Skills bundle:** metadata, input/output contract, provenance, side-effect tier and compatibility view; canonical, generated compatibility and Kilo/OpenAI/Claude adapters consume it.
- **Evidence/telemetry:** redacted trace-correlated logs, metrics, audit and evidence; local, test and future operational sinks fill it.

## Quality scenarios

- Inventory read: benchmark p95 <= 500 ms and >= 10 requests/s; these are not production SLOs.
- Dataset validation: 1,000 rows p95 <= 2 s in a documented benchmark environment.
- Unauthorized access: deny-by-default, structured redacted error and immutable audit event for every negative case.
- Retry/failure: one idempotent mutation effect and auditable job state after transient failure.
- Accessibility: keyboard and assistive use exposes semantic loading, empty, error, stale and indeterminate states; meaning never depends only on color.
- Reproducibility: identical declared synthetic/public/authorized inputs yield matching result/evidence digests and limitations.
- Recovery: migration failure restores a verified backup; institutional RPO/RTO/downtime values are not invented.
- Maintainability: two adapters pass the same seam contract without caller changes.
- Operability: `traceId` reconstructs a redacted request/job/data/drift incident timeline and rollback path.
- Bundle integrity: bundle gates, lockfile and canonical/compatibility parity pass after skill changes.

## Trade-offs

The layered monolith is selected over microservices, serverless and database-centric logic because it minimizes MVP operational complexity, avoids premature platform coupling and preserves seam-level testing. The single cutover is selected by ADR-062 because it leaves one clear final contract, accepting concentrated migration risk. Deterministic fallback remains alongside ML to preserve auditable degraded behavior. Open institutional values are not silently chosen.

## Dependencies and rollback

Domain policy precedes application orchestration; application facades precede API, frontend and jobs; persistence, ML and source adapters are injected behind contracts; jobs depend on persistence and observability; Skills depend on generated indexes and compatibility validation. Before cutover, rehearse migration and restore and verify the backup. During cutover, declare downtime, stop writes/jobs, migrate once, and validate contracts, data, security and observability. On any failed gate, abort, preserve evidence and restore the verified backup. Institutional RPO/RTO, maximum downtime, rollback authority and exhaustive consumer inventory remain open.

## Verification plan

1. Recompute every declared source digest and verify every relative link.
2. Validate JSON against `schemas/software-engineering/design-artifact.schema.json`.
3. Confirm all ten RequirementsArtifact inputs are approved, current, non-expired and routed to `to-tickets`.
4. Run seam contract, API, migration/restore, UI/accessibility, security-negative and reproducibility tests.
5. Execute the quality scenarios in a declared environment and separate benchmark objectives from production SLOs.
6. Run `check-all.mjs`, `validate-skills.mjs`, `audit-semantics.mjs`, compatibility dry-run and `git diff --check`.

## Blockers and limitations

Open release-policy values and final consumer inventory block migration execution and institutional release claims, not bounded ticket decomposition. This handoff claims no implementation, clinical accuracy, institutional production or SALMI integration evidence. The machine-readable artifact contains the complete provenance, risks, dependencies, adapters, rollback and verification records.
