# Repository audit — 2026-12-26

Status: **PASS**

The repository has 288 canonical skills, 273 distributable bundle skills, 288 compatibility symlinks, 21 orchestration roles, and 288 lockfile entries. The full gate passed all 26 gating checks with zero errors; one memory-directory check was skipped because `.agents/memory` is intentionally absent.

The audit resolved the scorer baseline and heuristic defects, missing Provenance/Artifact sections, absent behavioral fixtures, high-risk refusal metadata, and external-tool visibility for remote side effects. The current 282-skill scorer reports mean 74 and grades 4 A / 26 B / 219 C / 33 D / 0 F. The remaining D grades have no hard issues or missing fixtures and are attributable to size/model-tier scoring limits.

## Evidence

- `node .agents/skills/platform/validate-skills.mjs`: pass, 273 bundle skills.
- `node .agents/skills/platform/check-all.mjs`: pass, 26/26 gating checks, zero errors, one documented skip; 313 report-only warnings on the baseline and 289 after focused contract fixes (288 legacy-normalization warnings plus one low-risk body-budget warning for quant-backtest).
- `node .agents/skills/platform/audit-semantics.mjs`: pass, 288 skills and 1776 Markdown files.
- `npm run quality:audit`: pass, 0 errors and 0 warnings.
- `npm run security`: pass, 0 findings.
- `npm run traceability`: pass, 85/85 clauses resolved.
- `npm run permissions:check`: pass, 5 tests.
- `npm run io:check`: pass.
- `npm run evals:routing:check`: pass, 269 rows.
- Workflow, portfolio, output-release, and category audits: pass.
- `node --test tests/quality-scorer.test.mjs`: pass, 13 tests.
- `node --test tests/skill-contract.test.mjs`: pass, 4 tests.

Contract warning review classified the original 313 warnings as 288 legacy-frontmatter normalization warnings plus 12 missing high-risk refusal conditions and 12 external-tool visibility warnings (one skill overlapped). The 24 confirmed contract gaps were fixed; the remaining 288 warnings are compatibility debt under the documented legacy-normalization policy, not runtime failures. No gate errors remain.

The one remaining non-contract warning is a low-risk Agentskills body-budget advisory: `quant-backtest` is approximately 5,139 tokens against the 5,000-token soft budget. Its content is complete and security-sensitive; splitting it into references would be a maintainability refactor, not a stability correction, so it remains open.

Read-only GitHub inspection for commit `48569fa34f30108051263bce1551e7f556860c02` found current hosted runs successful: Validate Skills Bundle, Quality Gates, Prompt Regression Tests, and quirk skills ci. The latest manually dispatched Validate run also passed. These runs cover committed HEAD; uncommitted working-tree changes require a future push/PR to receive hosted validation.

Release workflow: `.github/workflows/release.yml` runs only for `v*` tag pushes, verifies versions and all gates, then creates or reconciles a GitHub Release with `contents: write`. No deployment workflow or deployment trigger is present. No release or deployment was triggered during this audit.
