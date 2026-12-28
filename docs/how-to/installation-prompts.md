# Installation and Update Prompts

This document is a pointer for the canonical installation and update prompts.

The full prompt bodies (Prompt A — first installation, Prompt B — incremental update) are maintained only in the main repository README: [Copy-and-paste installation prompts](../../README.md#copy-and-paste-installation-prompts). Copy the prompt that matches the target repository from that section.

## Operating contract

The prompts follow the same rules:

- Work in English, including generated documentation, commit messages, and push summaries.
- Verify the runtime before any mutation: `node --version` and `node --input-type=module -e "if (typeof import.meta.dirname !== 'string') process.exit(1)"`. Stop if the probe fails; do not silently downgrade the runtime requirement.
- Inspect first and mutate second.
- Use a temporary shallow clone of the canonical repository as the source of truth.
- Run a dry run without `--write` before applying any bundle change. A dry run must write nothing.
- Apply only after the dry-run JSON reports `status: "pass"`; validate only after the write command succeeds.
- Never use `--force` automatically.
- Never overwrite ADRs, project documentation, `CONTEXT.md`, `README.md`, product code, or local skills unless the prompt explicitly allows that path.
- If validation reports missing references for a newly added or updated skill, resolve only the minimal referenced fixture, evaluation, or schema paths needed (for example `evals/behavioral/**`, referenced test files, or `schemas/**`). Keep `docs/`, `adapters/`, `manifests/`, `README.md`, and product code untouched.
- Treat validator-generated traces such as `.agents/skills/platform/traces/*.jsonl` and environment-locked temporary artifacts as evidence or scratch state, never as commit candidates.
- Preserve existing symlinks when they already point to the correct canonical skill.
- Use SHA-256 content comparison so identical files are not rewritten.
- Commit only the intended files.
- Push only after validation and commit succeed, only when publication is authorized, and only to the repository's current branch; never force-push.
- Stop and report evidence when authentication, protected paths, conflicts, or validation failures block completion.

The synchronizer's JSON contract is authoritative. A dry run reports `mode: "dry-run"` and either `status: "pass"` or `status: "blocked"`; an applied run reports `mode: "write"`, `outcome: "passed"`, and the `report` fields `added`, `updated`, `preserved`, `excluded`, `skipped`, and `failed`. Conflict runs include `conflicts`; failed write validation includes `validationErrors`. Do not invent skill counts or treat a local commit as a successful push.
When a consumer intentionally owns a path, pass repeatable `--exclude-glob <pattern>` flags or create `.agents/quirk-sync-ignore.json` containing a JSON array of paths/globs. Exclusions are reported in `report.excluded`, preserved during `--write`, and never silently skipped.

## Recommended lifecycle

```mermaid
flowchart TD
    A[Choose prompt from README] --> B[Inspect target]
    B --> C[Clone canonical source]
    C --> D[Compare and dry-run]
    D --> E{Safe delta?}
    E -->|No| F[Report conflicts]
    E -->|Yes| G[Apply minimal changes]
    G --> H[Validate]
    H --> I{Pass?}
    I -->|No| J[Stop and report]
    I -->|Yes| K[Commit in English]
    K --> L[Push current branch]
```

The first-installation prompt establishes the bundle. The incremental-update prompt is the default maintenance path afterward. The update prompt is intentionally conservative: an equal skill is a no-op, a local modification is surfaced, and an upstream deletion is reviewed rather than silently removed.

## Consumer profile matrix

| Profile | `adapters/` | `manifests/` | `hooks/` | Metadata |
|---|---|---|---|---|
| `skill-lab` | Expected; lab-owned adapters are installed | Expected; bundle manifests are installed | Optional; only declared hooks are installed | `skills-lock.json` required; `skills.json` may contain layer metadata |
| `consumer-minimal` | Not required; do not synthesize it | Not required | Not required | Preserve host metadata; absent host CLI is `N/A` |
| `consumer-with-overrides` | Preserve excluded/local adapter paths | Preserve excluded/local manifest paths | Preserve host hooks unless explicitly included | Layer-level metadata and overrides are valid without per-skill `skills.json` records |

## Layered rollback

Before retrying a scoped sync after any partial failure, back up the target state and review the synchronizer report:

```sh
git diff > .quirk-sync-backup.patch
git status --short > .quirk-sync-status.txt
```

Rollback layers independently; inspect paths before restoring:

```sh
# (a) tracked bundle files only
git restore --source=HEAD --staged --worktree -- .agents/skills .agents/AGENTS.md skills-lock.json skills.json
# (b) compatibility symlinks only
git restore --source=HEAD --staged --worktree -- .claude/skills
# (c) untracked validator and temporary artifacts (remove only reviewed exact paths)
git status --short
```

Never stage validator traces (`.agents/skills/platform/traces/*.jsonl`), locked temp artifacts, backups, or status snapshots. If a trace or temp artifact cannot be removed because the environment denies deletion, report its exact leftover path.
