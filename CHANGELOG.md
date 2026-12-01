# Changelog

All notable changes to this project will be documented in this file.

The format is based on [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [Unreleased]

### Added

- Canonical Quirk Skills bundle import (runtime, corpus, adapters, schemas, tests)

### Changed

- Synchronize version metadata to 4.0.0
- Align commit/push governance in `AGENTS.md` and `.agents/skills/platform/contract-base.xml`

### Fixed

- Remove trailing whitespace in `docs/reference/agents/qslp-autopilot-protocol.md` and `tooling/case-studies/0001-internal-skills-hardening.md`
- Remove trailing blank line in `CATALOG.md`
- Remove out-of-scope `ADR-054` from issue #26 checkpoint evidence

### Migration notes (4.0.0)

QSLP protocol version bumps from `3.4.0` to `4.0.0`. The QSLP runner (`scripts/qslp-autopilot.mjs`) and lifecycle CLI (`scripts/skill-lifecycle.mjs`) now report `protocolVersion: "4.0.0"`. The `VERSION` file, `package.json`, `registry.yaml`, `skills.json`, README badge, and both `.claude-plugin` manifests are aligned to `4.0.0`.

**Compatibility impact:** QSLP consumers that read `protocolVersion` from `scripts/qslp-autopilot.mjs` output or `scripts/skill-lifecycle.mjs` version-check must expect `4.0.0` instead of `1.0.0`/`3.4.0`. No adapter contracts change; adapter names (`http:anthropic`, `http:openai-compatible`, `agent:command`, `mcp:stdio`) are unchanged.

**Rollback:** Restore `VERSION` to `3.4.0` and revert `scripts/qslp-autopilot.mjs` / `scripts/skill-lifecycle.mjs` protocol version constants to `1.0.0`; regenerate version surfaces and QSLP operation artifacts against the rolled-back candidate digest. Rollback verification requires `node .agents/skills/platform/validate-spec-compliance.mjs` and `node .agents/skills/platform/check-all.mjs` to pass against the `3.4.0` candidate.
