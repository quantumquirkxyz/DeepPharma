# Execution Evidence - 2026-12-02

This directory archives real command output from the DeepPharma workspace on 2026-12-02. Outputs are not synthetic and include command, working directory, date and exit status.

| Check | Command | Result | Artifact |
|---|---|---|---|
| API suite | `uv run pytest` from `apps/api` | PASS, 32 tests | `api-pytest.txt` |
| Isolated migration | `DATABASE_URL=sqlite:////tmp/deeppharma-execution-20261202.db uv run alembic upgrade head` from `apps/api` | PASS through `008_adr030_integrity` | `alembic-upgrade-isolated.txt` |
| Frontend lint | `bun run lint` from `apps/web` | PASS | `web-lint.txt` |
| Frontend typecheck | `bun x tsc --noEmit` from `apps/web` | PASS | `web-typecheck.txt` |
| Frontend build | `bun run build` from `apps/web` | PASS | `web-build.txt` |
| Diff check | `git diff --check` from repository root | PASS | `git-diff-check.txt` |

The API suite includes transactional dataset success, center-isolation and rollback tests, plus four migration lifecycle tests. The historical SQLite failure was not reproduced by the isolated migration or current migration tests, so no current failure evidence is claimed. Existing databases were not deleted or modified by the isolated check.
