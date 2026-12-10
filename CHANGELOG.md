# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- Add the fail-closed release-candidate evidence gate and reproducible local validation bundle for issue #71.


### Changed

- Close the M8 Neon integration review blockers with explicit UI degradation states, bounded service configuration, and recorded recovery evidence.

### Added

- Add disposable PostgreSQL backup, restore and rollback rehearsal evidence for DeepPharma issue #70.

- Add an approval-gated, hash-linked model lifecycle registry with ADR-009 states, trace-linked append-only events and anchored audit chains, plus drift evidence with explicit claim boundaries and alert handoff state for DeepPharma issue #56.
- Add a durable local SQLite job queue with leases, bounded retries, explicit cancellation and one auditable effect per idempotency key for DeepPharma issue #67.
- Add reproducible DeepPharma data and ML evidence pipeline for issue #65.
- Make risk idempotency claims observable only after adapter outcomes are committed for deterministic concurrent replays.
- Harden retry claims and adapter outcome persistence for DeepPharma issue #53.
- Add versioned API contract idempotency, explicit adapter recovery outcomes, and structured OpenAPI errors for DeepPharma issue #53.
- Add the M3 specification and architecture handoff for DeepPharma issue #52.
- Document and validate the layered execution-plane seam for DeepPharma issue #62.
- Canonical Quirk Skills bundle import (runtime, corpus, adapters, schemas, tests)
- Validate recorded Project #32 planning fields, ownership, membership capture boundary and M0-M9 milestone options in the governance validator
- Add fail-closed requirements traceability validation for RF/RNF, scenarios, tests, ADRs and continuity-state evidence.

### Changed

- Normalize release metadata after the issue #62 architecture delivery.
- Record the issue-8 tracker metadata and readiness implementation evidence.

- Keep the DeepPharma product version (`4.0.1`) separate from the Quirk Skills bundle version (`4.5.1`).
- Allow a bounded `RELEASE_METADATA_EXEMPTION=evidence-only` so tracked review and maintenance evidence under `.agents/skills/platform/artifacts/` (any evidence file type) does not force a bundle version bump.
- Align commit/push governance in `AGENTS.md` and `.agents/skills/platform/contract-base.xml`

### Fixed

- Enforce governance metadata, Project #32 evidence provenance, and canonical Skills parity validation.
- Remove trailing whitespace in `docs/reference/agents/qslp-autopilot-protocol.md` and `tooling/case-studies/0001-internal-skills-hardening.md`
- Remove trailing blank line in `CATALOG.md`
- Remove out-of-scope `ADR-054` from issue #26 checkpoint evidence

### Historical migration notes (4.0.0)

The 4.0.0 release bumped the QSLP protocol from `3.4.0` to `4.0.0`. That historical release aligned its bundle metadata at the time; it does not change the current product version (`4.0.1`) or current Quirk Skills bundle version (`4.5.1`).

**Compatibility impact:** QSLP consumers that read `protocolVersion` from `scripts/qslp-autopilot.mjs` output or `scripts/skill-lifecycle.mjs` version-check must expect `4.0.0` instead of `1.0.0`/`3.4.0`. No adapter contracts change; adapter names (`http:anthropic`, `http:openai-compatible`, `agent:command`, `mcp:stdio`) are unchanged.

**Rollback:** `VERSION` and the runner/lifecycle protocol constants were separate baselines before the bump (`VERSION` `3.4.0`, `scripts/qslp-autopilot.mjs` / `scripts/skill-lifecycle.mjs` `1.0.0`). To rollback: restore `VERSION` to `3.4.0`, revert `scripts/qslp-autopilot.mjs` and `scripts/skill-lifecycle.mjs` `protocolVersion`/`VERSION` constants to `1.0.0`, regenerate all version surfaces and QSLP operation artifacts against the rolled-back candidate digest. Rollback verification requires `node .agents/skills/platform/validate-spec-compliance.mjs` and `node .agents/skills/platform/check-all.mjs` to pass against the `3.4.0` candidate.

**Deprecation notes:** QSLP protocol versions `1.0.0` and `3.4.0` are deprecated. Consumers reading `protocolVersion` from QSLP runner output must update to expect `4.0.0`. Adapter contracts (`agent:command`, `mcp:stdio`, `http:anthropic`, `http:openai-compatible`) are unchanged and remain supported.

## [4.0.1]

- Issue #8 tracker metadata and readiness evidence.
